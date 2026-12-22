"""Validate one JSON file per account-day and optionally export a flat CSV."""
import argparse
import csv
import json
import re
from collections import Counter
from datetime import date
from pathlib import Path
from recipes import RECIPES

ROOT = Path(__file__).resolve().parents[1] / 'data' / 'records'
FIELDS = 'date source plot water depth children new_color copies notes'.split()
CAP = {1:10, 2:8, 3:6}


def check(ok, message):
    if not ok:
        raise ValueError(message)


def unique(pairs):
    obj = dict(pairs)
    check(len(obj) == len(pairs), 'duplicate JSON key')
    return obj


def validate(doc):
    check(type(doc) is dict and {'date','source','plots'} <= set(doc) <= {'date','source','plots','uid'}, 'document keys')
    if 'uid' in doc:
        check(isinstance(doc['uid'],str) and re.fullmatch('[0-9]{1,19}',doc['uid']), 'game uid')
    day, source = doc['date'], doc['source']
    check(isinstance(day,str) and date.fromisoformat(day).isoformat() == day, 'date')
    if isinstance(source,str) and source.startswith('ext-uid-'):
        check('uid' in doc and source=='ext-uid-'+doc['uid'], 'uid mismatch')
    else:
        check(isinstance(source,str) and re.fullmatch(r'[1234]|ext[89]|ext-[a-z0-9][a-z0-9-]{0,22}',source) and not re.search(r'uid|[0-9]{8,}',source), 'source')
    check(type(doc['plots']) is list and doc['plots'], 'empty plots')
    ids, totals, rows = set(), Counter(), []
    for p in doc['plots']:
        required = {'id','species','water','results'}
        check(type(p) is dict and required <= p.keys() <= required | {'blocks'}, 'plot keys')
        pid, species, water = p['id'], p['species'], p['water']
        check(isinstance(pid,str) and re.fullmatch('[a-z][a-z0-9-]{0,31}',pid) and not re.search(r'uid|[0-9]{8,}',pid) and pid not in ids, 'plot id')
        ids.add(pid)
        check(isinstance(species,str) and species in RECIPES, 'species')
        check(type(water) is int and 0 <= water <= 4, 'water')
        recipes = RECIPES[species]
        if 'blocks' in p:
            valid = set('.#'+''.join(recipes)) | {v for d,v in recipes.values()}
            check(type(p['blocks']) is list and p['blocks'], 'blocks')
            for b in p['blocks']:
                check(type(b) is list and b and all(type(s) is str and s and set(s)<=valid for s in b)
                      and len(set(map(len,b))) == 1, 'grid')
        seen = set()
        check(type(p['results']) is list and p['results'], 'empty results')
        for r in p['results']:
            keys = {'depth','children','new_color'}
            check(type(r) is dict and keys <= r.keys() <= keys | {'notes'}, 'result keys')
            d,n,k = r['depth'],r['children'],r['new_color']
            check(all(type(x) is int for x in (d,n,k)) and 0 <= k <= n, 'counts')
            check(d in {i for i,v in recipes.values()} and d not in seen, 'depth')
            seen.add(d)
            totals[d] += k
            check(totals[d] <= CAP[d], 'daily new color cap exceeded')
            note = r.get('notes','')
            check(type(note) is str and len(note)<=300 and not re.search(
                r'(?i)uid|https?://|@|[a-z]:[\\/]|[0-9]{8,}|[\x00-\x1f]|^\s*[=+\-]',note), 'unsafe notes')
            rows.append(dict(zip(FIELDS,[day,source,pid,water,d,n,k,n-k,note])))
    return rows


def load(root=ROOT):
    rows = []
    for f in sorted(root.rglob('*')):
        try:
            check(not f.is_symlink(),'no symlinks')
            if f.is_dir():
                continue
            check(f.suffix == '.json' and f.stat().st_size <= 262144, 'expected small JSON')
            doc = json.loads(f.read_text(encoding='utf-8-sig'),object_pairs_hook=unique)
            part = validate(doc)
            check(f.relative_to(root).as_posix() == doc['date']+'/'+doc['source']+'.json','path mismatch')
            rows.extend(part)
        except ValueError as e:
            raise ValueError(f'{f}: {e}') from e
    check(rows,'no records')
    return rows


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--export', type=Path)
    args = parser.parse_args()
    rows = load()
    print(len(rows),'rows;',sum(r['children'] for r in rows),'children;',sum(r['new_color'] for r in rows),'new')
    if args.export:
        with args.export.open('x',encoding='utf-8-sig',newline='') as out:
            writer = csv.DictWriter(out,fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(rows)
