"""Build a compact, attributed snapshot from local MIT-licensed upstream checkouts.

Usage: python tools/build_data.py path/to/TrueshotLodge path/to/Forever-Hunter-Pets
Requires lupa (development only). No upstream addon code is bundled or executed in game.
"""
import hashlib
import argparse
from datetime import date
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / '.tools'))
sys.path.insert(0, str(ROOT / '.tools'))
from lupa.lua51 import LuaRuntime


def lua(v):
    if v is None: return 'nil'
    if isinstance(v, bool): return 'true' if v else 'false'
    if isinstance(v, str): return json.dumps(v, ensure_ascii=False)
    if isinstance(v, (int, float)): return str(v)
    if isinstance(v, list): return '{' + ','.join(map(lua, v)) + '}'
    return '{' + ','.join('[' + lua(k) + ']=' + lua(x) for k, x in v.items()) + '}'


def build(tsl, fhp, checked):
    runtime = LuaRuntime(unpack_returned_tuples=True)
    ns = runtime.table()
    date.fromisoformat(checked)
    manifest = {'sources': [], 'checked': checked}
    for folder, url, files in [
        (tsl, 'https://github.com/chazlander/TrueshotLodge', ['data/NPCs.lua', 'data/Abilities.lua']),
        (fhp, 'https://github.com/Jazzman1976/Forever-Hunter-Pets', ['tools/data.json']),
    ]:
        commit = subprocess.check_output(['git', '-C', str(folder), 'rev-parse', 'HEAD'], text=True).strip()
        manifest['sources'].append({'url': url, 'commit': commit, 'files': {
            f: hashlib.sha256((folder / f).read_bytes()).hexdigest() for f in files}})
    for f in ['NPCs.lua', 'Abilities.lua']:
        runtime.execute((tsl / 'data' / f).read_text(encoding='utf-8'), 'Source', ns)
    observations = json.loads((fhp / 'tools/data.json').read_text(encoding='utf-8'))
    beasts, spells = {}, {}
    for id, b in sorted(ns.TameableNPCs.items()):
        beasts[id] = {'name': b.name, 'family': b.family,
                      'tamed': bool(b.tamed), 'skills': []}
        if b.not_tameable: beasts[id]['untameable'] = True
        if b.speed_tamed and b.speed:
            beasts[id]['speed'] = b.speed
            beasts[id]['speedConfidence'] = 1
    for key, a in sorted(ns.TameableAbilities.items()):
        if a.trainer or a.attack_speed: continue
        for r in a.ranks.values():
            if not r.spell_id: continue
            spells[r.spell_id] = {'name': a.name, 'rank': r.rank, 'level': r.pet_level}
            for id in (r.npc_ids.values() if r.npc_ids else []):
                if id in beasts:
                    beasts[id]['skills'].append({'id': r.spell_id, 'confidence': 1})
    # Preserve the second source's explicit confidence, including uncertain reports.
    for a in observations['abilities']:
        ranks = {r['rank']: r for r in a['ranks']}
        for t in a['teach']:
            b, r = beasts.get(t['id']), ranks.get(t['rank'])
            if b is None or r is None or t.get('conf', 1) >= 3: continue
            confidence = t.get('conf', 1)
            if a['kind'] == 'trait':
                if 'speed' not in b and a.get('speed'):
                    b['speed'], b['speedConfidence'] = a['speed'], confidence
                continue
            if a['source'] != 'tame': continue
            sid = r['id']
            # Existing English names from the larger dataset, otherwise resolve in client.
            spells.setdefault(sid, {'name': a.get('en') or 'Spell #' + str(sid),
                                    'rank': r['rank'], 'level': r.get('level')})
            found = next((x for x in b['skills'] if x['id'] == sid), None)
            if found: found['confidence'] = confidence
            else: b['skills'].append({'id': sid, 'confidence': confidence})
    # Small, reviewed factual additions with per-record web provenance. Never
    # import a family's "can learn" list as skills a wild creature teaches.
    review_path = ROOT / 'tools' / 'reviewed_overrides.json'
    reviews = json.loads(review_path.read_text(encoding='utf-8'))
    manifest['reviewedOverrides'] = {
        'sha256': hashlib.sha256(review_path.read_bytes()).hexdigest(), 'records': reviews}
    for review in reviews:
        b = beasts[review['npc']]
        if review.get('tamed') is True:
            b['tamed'] = True
        if 'speed' in review:
            assert .5 <= review['speed'] <= 5
            b['speed'], b['speedConfidence'] = review['speed'], 1
        excluded = set(review.get('excludeSkills', []))
        b['skills'] = [skill for skill in b['skills'] if skill['id'] not in excluded]
        for sid in review.get('addSkills', []):
            assert sid in spells, f'Unknown reviewed spell {sid}'
            if not any(s['id'] == sid for s in b['skills']):
                b['skills'].append({'id': sid, 'confidence': 1})
    for b in beasts.values(): b['skills'].sort(key=lambda x: x['id'])
    blocked = observations.get('nichtZaehmbar', [])
    data = {'date': checked, 'beasts': beasts,
            'spells': spells, 'blocked': blocked}
    (ROOT / 'HunterLens' / 'Data.lua').write_text(
        '-- Derived from TrueshotLodge and Forever Hunter Pets (MIT). See SOURCES.md and included licenses.\n'
        '-- Generated by tools/build_data.py; NPC IDs identify creatures, never localized names.\n'
        'local _, ns = ...\nns.Data = ' + lua(data) + '\n', encoding='utf-8')
    manifest['counts'] = {'beasts': len(beasts), 'spells': len(spells),
                          'withSkills': sum(bool(b['skills']) for b in beasts.values()),
                          'withTamedSpeed': sum('speed' in b for b in beasts.values()),
                          'confirmedTames': sum(b['tamed'] for b in beasts.values())}
    (ROOT / 'tools' / 'source_manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    print(manifest['counts'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('trueshot', type=Path)
    parser.add_argument('forever_pets', type=Path)
    parser.add_argument('--checked-date', required=True, help='Source review date, YYYY-MM-DD')
    args = parser.parse_args()
    build(args.trueshot, args.forever_pets, args.checked_date)
