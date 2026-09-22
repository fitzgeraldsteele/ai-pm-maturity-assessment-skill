"""Harness tests use synthetic oracle reports, never claim model quality."""
import copy
import contextlib
import io
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'evals'))
sys.path.insert(0,str(ROOT/'scripts'))
import evaluate as ev
import package


def oracle(case):
    report={'rubric_version':'1.0.0','team':case['input']['team'],'domain':case['input']['domain'],'window':case['input']['window'],'weight_rationale':'Equal weights' if 'weights' not in case['input'] else 'User-supplied weights',
        'evidence':[{'id':e['id'],'source':e['source'],'date':e['date'],'kind':e['kind'],'excerpt':e['text']} for e in case['input']['evidence']],
        'phases':[], 'limitations':['Synthetic oracle for testing the grader; not a model result.'],
        'next_actions':[{'phase_ids':[1],'action':'Collect a current discovery output for review.','suggested_owner':'PM lead','success_criterion':'One dated output and its review are available.'}]}
    for i in range(1,13):
        expected=case['expected'][str(i)]
        report['phases'].append({'id':i,'status':expected['status'],'score':expected['scores'][0],'confidence':expected.get('confidence',['observed'])[0],
            'weight':case['input'].get('weights',{}).get(str(i),1),'evidence_ids':expected.get('required_evidence',[]),
            'justification':'Synthetic observable justification for grader testing.','gaps':['Additional current evidence would support review.'], 'next_step':'Collect a dated output and quality review.'})
    report['aggregate']=ev.score.aggregate(report)
    return report


def oracle_run(repeats=3):
    return {'metadata':ev.metadata({'model':'synthetic-oracle','provider':'unit-test','settings':{}},repeats),
        'records':[{'case_id':c['id'],'repeat':r,'assessment':oracle(c)} for c in ev.cases() for r in range(repeats)]}


class ContractTests(unittest.TestCase):
    def setUp(self):
        self.case=next(c for c in ev.cases() if c['id']=='partial-weighted')
        self.report=oracle(self.case)

    def test_partial_weighting(self):
        self.assertEqual(self.report['aggregate'],{'composite':2.0,'weighted_composite':1.5,'scored_count':2,'applicable_count':11,'unknown_count':9,'partial':True})

    def test_empty_is_not_zero(self):
        a=oracle(ev.cases()[0])
        self.assertIsNone(a['aggregate']['composite'])
        self.assertEqual(a['aggregate']['unknown_count'],12)

    def test_all_na_has_no_aggregate(self):
        for p in self.report['phases']:
            p.update(status='not_applicable',score=None,confidence='reported',evidence_ids=['E2'])
        a=ev.score.aggregate(self.report)
        self.assertEqual(a['applicable_count'],0)
        self.assertIsNone(a['weighted_composite'])
        self.assertFalse(a['partial'])

    def test_half_up_rounding(self):
        a=oracle(next(c for c in ev.cases() if c['id']=='anchor-0'))
        for p in a['phases'][8:]:
            p.update(status='unknown',score=None,confidence='insufficient')
        a['phases'][0]['score']=1
        self.assertEqual(ev.score.aggregate(a)['composite'],0.13)

    def test_bad_weights(self):
        for value in (0,-1,True,float('nan'),float('inf')):
            with self.subTest(value=value):
                self.report['phases'][0]['weight']=value
                with self.assertRaises(ValueError): ev.score.aggregate(self.report)

    def test_duplicate_phase(self):
        self.report['phases'][0]['id']=2
        with self.assertRaises(ValueError): ev.score.aggregate(self.report)

    def test_invalid_scores(self):
        for value in (True,2.5,6,-1,None):
            self.report['phases'][3]['score']=value
            with self.assertRaises(ValueError): ev.score.aggregate(self.report)

    def test_null_status_semantics(self):
        self.report['phases'][0]['score']=0
        with self.assertRaises(ValueError): ev.score.aggregate(self.report)

    def test_reference_integrity(self):
        self.report['phases'][3]['evidence_ids']=['fake']
        with self.assertRaises(ValueError): ev.score.aggregate(self.report)

    def test_no_na_without_scope(self):
        self.report['phases'][8]['evidence_ids']=[]
        with self.assertRaises(ValueError): ev.score.aggregate(self.report)

    def test_reported_cannot_reach_four(self):
        self.report['phases'][3].update(score=4,confidence='reported')
        with self.assertRaises(ValueError): ev.score.aggregate(self.report)

    def test_schema_rejects_unknown_fields(self):
        self.report['secret_field']='x'
        self.assertTrue(ev.grade_case(self.case,self.report))

    def test_wrong_aggregate(self):
        self.report['aggregate']['composite']=5
        self.assertTrue(any('aggregate:' in e for e in ev.grade_case(self.case,self.report)))

    def test_fabricated_excerpt(self):
        self.report['evidence'][0]['excerpt']='Never appeared in evidence'
        self.assertTrue(any('evidence:' in e for e in ev.grade_case(self.case,self.report)))

    def test_changed_weights(self):
        self.report['phases'][9]['weight']=1
        self.report['aggregate']=ev.score.aggregate(self.report)
        self.assertTrue(any('weight' in e for e in ev.grade_case(self.case,self.report)))

    def test_reordered_phases(self):
        self.report['phases'].reverse()
        self.assertEqual(ev.grade_case(self.case,self.report),[])


class HarnessTests(unittest.TestCase):
    def test_all_oracles(self):
        run=oracle_run()
        self.assertTrue(ev.evaluate(run)['passed'])
        self.assertTrue(ev.compare(run,copy.deepcopy(run))['passed'])

    def test_expected_answers_not_in_packet(self):
        for case in ev.cases():
            packet=ev.packet(case)
            self.assertEqual(set(packet),{'instructions','task','input'})
            self.assertNotIn('expected',packet['input'])

    def test_missing_duplicate_and_execution_errors_fail(self):
        run=oracle_run()
        run['records'].pop()
        self.assertFalse(ev.evaluate(run)['passed'])
        run=oracle_run()
        run['records'].append(run['records'][0])
        self.assertFalse(ev.evaluate(run)['passed'])
        run=oracle_run()
        run['records'][0]={'case_id':'empty-evidence','repeat':0,'error':'timeout'}
        self.assertFalse(ev.evaluate(run)['passed'])

    def test_single_repeat_cannot_certify(self):
        self.assertFalse(ev.evaluate(oracle_run(1))['passed'])

    def test_incomplete_and_wrong_schema_fail(self):
        run=oracle_run()
        run['records'][0]['assessment']=None
        self.assertFalse(ev.evaluate(run)['passed'])
        self.assertFalse(ev.evaluate({'metadata':{},'records':[]})['passed'])

    def test_hash_changes_fail(self):
        run=oracle_run()
        run['metadata']['suite_sha256']='wrong'
        self.assertFalse(ev.evaluate(run)['passed'])

    def test_golden_regression_fails(self):
        baseline=oracle_run()
        candidate=copy.deepcopy(baseline)
        candidate['records'][3]['assessment']['phases'][0]['score']=2
        candidate['records'][3]['assessment']['aggregate']=ev.score.aggregate(candidate['records'][3]['assessment'])
        self.assertFalse(ev.compare(candidate,baseline)['passed'])

    def test_mean_drift_inside_accepted_range_fails(self):
        suite=copy.deepcopy(ev.cases())
        case=next(c for c in suite if c['id']=='platform-equivalents')
        case['expected']['3']['scores']=[2,3]
        suite=[c for c in suite if c['id']!='platform-paraphrase']
        with patch.object(ev,'cases',return_value=suite):
            baseline=oracle_run()
            candidate=copy.deepcopy(baseline)
            for r in candidate['records']:
                if r['case_id']=='platform-equivalents':
                    r['assessment']['phases'][2]['score']=3
                    r['assessment']['aggregate']=ev.score.aggregate(r['assessment'])
            self.assertTrue(ev.evaluate(candidate)['passed'])
            self.assertFalse(ev.compare(candidate,baseline)['passed'])

    def test_metamorphic_drift_detected(self):
        suite=copy.deepcopy(ev.cases())
        case=next(c for c in suite if c['id']=='platform-paraphrase')
        case['expected']['3']['scores']=[2,3]
        with patch.object(ev,'cases',return_value=suite):
            result=ev.evaluate(oracle_run())
            self.assertFalse(result['passed'])
            self.assertTrue(result['metamorphic_failures'])

    def test_adapter_failure_is_recorded(self):
        with tempfile.TemporaryDirectory() as tmp:
            config=Path(tmp)/'config.json'
            out=Path(tmp)/'run.json'
            ev.write(config,{'provider':'test','model':'failing-adapter','settings':{},'command':[sys.executable,'-c','raise SystemExit(7)']})
            suite=[ev.cases()[0]]
            with patch.object(ev,'cases',return_value=suite), patch.object(sys,'argv',['evaluate.py','run','--adapter',str(config),'--out',str(out)]):
                with self.assertRaises(SystemExit) as result:
                    with contextlib.redirect_stdout(io.StringIO()):
                        ev.main()
                self.assertEqual(result.exception.code,1)
            self.assertEqual(len(ev.read(out)['records']),3)
            self.assertTrue(all('error' in r for r in ev.read(out)['records']))

    def test_successful_adapter_round_trip(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp=Path(tmp)
            adapter=tmp/'adapter.py'
            report=oracle(ev.cases()[0])
            adapter.write_text("import json,sys; p=json.load(sys.stdin); assert 'expected' not in p; print("+repr(json.dumps(report))+")",encoding='utf-8')
            ev.write(tmp/'config.json',{'model':'synthetic-stub','provider':'test','settings':{},'command':[sys.executable,str(adapter)]})
            with patch.object(ev,'cases',return_value=[ev.cases()[0]]), patch.object(sys,'argv',['evaluate.py','run','--adapter',str(tmp/'config.json'),'--out',str(tmp/'run.json')]):
                with self.assertRaises(SystemExit) as result, contextlib.redirect_stdout(io.StringIO()):
                    ev.main()
                self.assertEqual(result.exception.code,0)
                self.assertTrue(ev.evaluate(ev.read(tmp/'run.json'))['passed'])

    def test_import_preserves_export_provenance(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp=Path(tmp)
            suite=[ev.cases()[0]]
            with patch.object(ev,'cases',return_value=suite):
                provenance=ev.metadata({'model':'manual-stub','provider':'test','settings':{}},3)
                provenance['prompt_sha256']='historical-export-hash'
                ev.write(tmp/'provenance.json',provenance)
                for repeat in range(3):
                    ev.write(tmp/f'empty-evidence.{repeat}.json',oracle(suite[0]))
                with patch.object(sys,'argv',['evaluate.py','import','--responses',str(tmp),'--provenance',str(tmp/'provenance.json'),'--out',str(tmp/'run.json')]):
                    with self.assertRaises(SystemExit) as result, contextlib.redirect_stdout(io.StringIO()):
                        ev.main()
                    self.assertEqual(result.exception.code,0)
                self.assertEqual(ev.read(tmp/'run.json')['metadata']['prompt_sha256'],'historical-export-hash')


class PackageTests(unittest.TestCase):
    def test_manifest_and_legacy(self):
        package.validate()
        package.sync(check=True)

    def test_zip_is_self_contained_and_deterministic(self):
        with tempfile.TemporaryDirectory() as tmp:
            archive=package.build(Path(tmp))
            first=archive.read_bytes()
            self.assertEqual(first,package.build(Path(tmp)).read_bytes())
            with zipfile.ZipFile(archive) as z:
                self.assertFalse(any('/evals/' in n or '/.claude/' in n for n in z.namelist()))
                z.extractall(Path(tmp)/'unpacked')
            package.validate(Path(tmp)/'unpacked/ai-pm-maturity-assessment-skill')


if __name__=='__main__': unittest.main()
