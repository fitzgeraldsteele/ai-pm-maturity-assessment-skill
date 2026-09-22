"""Deterministic score arithmetic; Python 3.10+, no external dependencies."""
import argparse
from decimal import Decimal, ROUND_HALF_UP
import json
import math
from pathlib import Path


def aggregate(report):
    phases = report['phases']
    ids = [p['id'] for p in phases]
    if any(type(i) is not int for i in ids) or sorted(ids) != list(range(1, 13)):
        raise ValueError('Exactly one of each phase ID 1..12 is required')
    evidence = report['evidence']
    evidence_ids = [e['id'] for e in evidence]
    if len(set(evidence_ids)) != len(evidence_ids):
        raise ValueError('Duplicate evidence ID')
    evidence_by_id = {e['id']: e for e in evidence}
    for p in phases:
        status, score, weight = p['status'], p['score'], p['weight']
        if status not in ('scored', 'unknown', 'not_applicable'):
            raise ValueError('Invalid phase status')
        if status == 'scored':
            if type(score) is not int or not 0 <= score <= 5:
                raise ValueError('Scored phases require an integer 0..5')
            if not p['evidence_ids'] or p['confidence'] == 'insufficient':
                raise ValueError('Scored phases require evidence and confidence')
            if score >= 4 and p['confidence'] == 'reported':
                raise ValueError('Levels 4..5 require observed evidence')
        elif score is not None:
            raise ValueError('Unscored phases require null scores')
        if status == 'unknown' and p['confidence'] != 'insufficient':
            raise ValueError('Unknown confidence must be insufficient')
        if status == 'not_applicable' and (not p['evidence_ids'] or p['confidence'] == 'insufficient'):
            raise ValueError('N/A requires a cited scope decision')
        if type(weight) not in (int, float) or not math.isfinite(weight) or weight <= 0:
            raise ValueError('Weights must be finite and positive')
        if len(set(p['evidence_ids'])) != len(p['evidence_ids']) or not set(p['evidence_ids']) <= set(evidence_ids):
            raise ValueError('Invalid evidence reference')
        if status != 'unknown':
            kinds = {evidence_by_id[i]['kind'] for i in p['evidence_ids']}
            confidence = p['confidence']
            if confidence not in ('observed', 'reported', 'mixed'):
                raise ValueError('Invalid confidence')
            if confidence == 'reported' and kinds != {'interview'}:
                raise ValueError('Reported confidence requires interview evidence')
            if confidence == 'observed' and 'artifact' not in kinds:
                raise ValueError('Observed confidence requires artifact evidence')
            if confidence == 'mixed' and kinds != {'artifact', 'interview'}:
                raise ValueError('Mixed confidence requires artifacts and interview evidence')
    scored = [p for p in phases if p['status'] == 'scored']
    unknown = sum(p['status'] == 'unknown' for p in phases)
    def rounded(n): return float(n.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))
    return {
        'composite': rounded(sum(Decimal(p['score']) for p in scored) / len(scored)) if scored else None,
        'weighted_composite': rounded(sum(Decimal(p['score']) * Decimal(str(p['weight'])) for p in scored) / sum(Decimal(str(p['weight'])) for p in scored)) if scored else None,
        'scored_count': len(scored),
        'applicable_count': sum(p['status'] != 'not_applicable' for p in phases),
        'unknown_count': unknown,
        'partial': bool(unknown),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('assessment', type=Path)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    try:
        report = json.loads(args.assessment.read_text(encoding='utf-8'))
        result = aggregate(report)
        if args.check and report.get('aggregate') != result:
            raise ValueError('Aggregate mismatch: expected ' + json.dumps(result))
        print(json.dumps(result, indent=2))
    except (ValueError, KeyError, TypeError, OSError) as exc:
        parser.exit(1, str(exc) + '\n')


if __name__ == '__main__':
    main()
