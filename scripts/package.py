"""Validate and package the portable plugin; keep legacy skill installs in sync."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import zipfile

import yaml
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
CANONICAL = ROOT / 'skills/ai-pm-maturity-assessment'
LEGACY = ROOT / '.claude/skills/ai-pm-maturity-assessment'


def skill_files():
    return sorted(p for p in CANONICAL.rglob('*') if p.is_file() and '__pycache__' not in p.parts)


def validate(root=ROOT):
    root = root.resolve()
    manifest = json.loads((root/'plugin.json').read_text(encoding='utf-8'))
    schema = json.loads((ROOT/'schemas/plugin-1.0.0.schema.json').read_text(encoding='utf-8'))
    Draft202012Validator(schema).validate(manifest)
    if manifest['name'] != 'ai-pm-maturity-assessment-skill':
        raise ValueError('Unexpected package identity')
    for p in root.rglob('*'):
        if any(x in p.parts for x in ('.git','.deps','.venv','__pycache__','dist')):
            continue
        if not p.resolve().is_relative_to(root):
            raise ValueError('Package path escapes root: '+str(p))
    skills = root / 'skills'
    discovered = list(skills.glob('*/SKILL.md'))
    if not discovered:
        raise ValueError('No discoverable skills')
    for entry in discovered:
        text = entry.read_text(encoding='utf-8')
        frontmatter = yaml.safe_load(text.split('---',2)[1])
        if frontmatter['name'] != entry.parent.name or not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*',frontmatter['name']):
            raise ValueError('Invalid skill name')
        if len(frontmatter['name']) > 64 or not 1 <= len(frontmatter['description']) <= 1024:
            raise ValueError('Invalid skill discovery metadata')
        for link in re.findall(r'\]\(([^)]+)\)',text):
            if '://' not in link:
                target = (entry.parent/link).resolve()
                if not target.is_relative_to(root) or not target.is_file():
                    raise ValueError('Missing/escaping skill reference '+link)
    # Native Codex compatibility metadata must never alter the portable core.
    codex = json.loads((root/'.codex-plugin/plugin.json').read_text(encoding='utf-8'))
    if any(codex[k] != manifest[k] for k in ('name','version','author')) or codex['skills'] != './skills/':
        raise ValueError('Codex compatibility manifest drift')
    return manifest


def sync(check=False):
    expected = {p.relative_to(CANONICAL) for p in skill_files()}
    actual = {p.relative_to(LEGACY) for p in LEGACY.rglob('*') if p.is_file() and '__pycache__' not in p.parts}
    if check and actual != expected:
        raise ValueError('Legacy file set drift; run scripts/package.py sync')
    if actual - expected:
        raise ValueError('Unexpected legacy files; review before removing: '+str(actual-expected))
    for p in skill_files():
        dest = LEGACY/p.relative_to(CANONICAL)
        if check:
            if not dest.exists() or dest.read_bytes() != p.read_bytes():
                raise ValueError('Legacy copy drift: '+str(dest))
        else:
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(p,dest)


def build(out):
    manifest = validate()
    sync(check=True)
    selected = [ROOT/'plugin.json',ROOT/'.codex-plugin/plugin.json',*skill_files()]
    out.mkdir(parents=True,exist_ok=True)
    path = out/f'{manifest["name"]}-{manifest["version"]}.zip'
    with zipfile.ZipFile(path,'w',compression=zipfile.ZIP_DEFLATED) as z:
        for p in sorted(selected):
            name = manifest['name']+'/'+p.relative_to(ROOT).as_posix()
            info = zipfile.ZipInfo(name,date_time=(2026,1,1,0,0,0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            z.writestr(info,p.read_bytes().replace(b'\r\n', b'\n'))
    checksum = hashlib.sha256(path.read_bytes()).hexdigest()
    path.with_suffix('.zip.sha256').write_text(checksum+'  '+path.name+'\n',encoding='utf-8')
    print(path)
    print(checksum)
    return path


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode',choices=['validate','sync','build'])
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--out',type=Path,default=ROOT/'dist')
    args=parser.parse_args()
    if args.mode=='sync': sync(args.check)
    elif args.mode=='validate':
        validate()
        sync(True)
        print('Portable manifest, skill references, containment, and compatibility checks passed')
    else: build(args.out)


if __name__=='__main__': main()
