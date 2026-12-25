import csv
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from validate import load, validate, unique


class Records(unittest.TestCase):
    def setUp(self):
        self.doc=json.loads((ROOT/'examples/observation.json').read_text(encoding='utf8'))
        self.plot=self.doc['plots'][0]
        self.result=self.plot['results'][0]

    def test_identifiers(self):
        for key,value in [('source','ext-12345678'),('source','ext-uid7'),('source','extfoo'),('id','plot-12345678')]:
            doc=json.loads(json.dumps(self.doc))
            target=doc if key=='source' else doc['plots'][0]
            target[key]=value
            with self.assertRaises(ValueError):
                validate(doc)

    def test_uid(self):
        self.doc.update(uid='001234567',source='ext-uid-001234567')
        validate(self.doc)
        for bad in ['1234567', 1234567, '', 'name', '9'*20]:
            self.doc['uid']=bad
            with self.assertRaises(ValueError):
                validate(self.doc)

    def test_preselected(self):
        with (ROOT/'data/preselected.csv').open(encoding='utf-8') as f:
            keys=[(r['date'],r['source']) for r in csv.DictReader(f)]
        self.assertEqual(len(set(keys)),len(keys))
        with (ROOT/'data/sources.csv').open(encoding='utf8') as f:
            tags={(r['date'],r['source']):r['sampling'] for r in csv.DictReader(f)}
        self.assertEqual(set(keys), {k for k,v in tags.items() if v in ('历史预选组','事前选定')})
        rows=load()
        for day,source in keys:
            self.assertTrue(source.startswith('ext-'))
            group=[r for r in rows if (r['date'],r['source'])==(day,source)]
            self.assertTrue(group)
            if tags[day,source]=='历史预选组':
                self.assertTrue(all(r['water']==4 for r in group))
            else:
                self.assertTrue(all(r['water'] in range(5) for r in group))

    def test_mixed_water(self):
        group=[r for r in load() if (r['date'],r['source'])==('2026-12-24','ext-ouyang')]
        self.assertEqual({(r['plot'],r['water']) for r in group},
                         {('plot-1',4),('plot-2',1),('plot-3',3)})
        self.assertEqual(sum(r['children'] for r in group if r['water']!=4),0)

    def test_history(self):
        with (ROOT/'data/snapshots/2026-12-14/observations.csv').open(encoding='utf-8-sig') as f:
            old=list(csv.DictReader(f))
        self.assertEqual(len(old),21)
        current={(r['date'],r['source'],r['plot'],str(r['depth'])):r for r in load()}
        for r in old:
            key=tuple(r[k] for k in ('date','source','plot','depth'))
            self.assertEqual(r,{k:str(v) for k,v in current[key].items()})

    def test_copies(self):
        self.assertEqual(validate(self.doc)[0]['copies'],1)

    def test_zero_and_mixed(self):
        self.plot.pop('blocks')
        self.plot['results'].append(dict(depth=2,children=0,new_color=0))
        self.assertEqual(len(validate(self.doc)),2)

    def test_invalid(self):
        for obj,key,value in [(self.doc,'date','2026-02-30'),(self.plot,'water',5),
                              (self.plot,'blocks',[['WWW','O']]),(self.result,'children',True),
                              (self.result,'new_color',2),(self.result,'notes','=unsafe'),
                              (self.result,'depth',4)]:
            with self.subTest(key=key):
                old=obj[key]
                obj[key]=value
                with self.assertRaises(ValueError):
                    validate(self.doc)
                obj[key]=old

    def test_duplicates(self):
        self.plot['results'].append(self.result)
        with self.assertRaises(ValueError):
            validate(self.doc)
        with self.assertRaises(ValueError):
            json.loads('{"x":1,"x":2}',object_pairs_hook=unique)

    def test_account_cap(self):
        self.plot.pop('blocks')
        self.result.update(children=6,new_color=5)
        self.doc['plots'].append(dict(self.plot,id='south'))
        validate(self.doc)
        self.result.update(new_color=6)
        with self.assertRaises(ValueError):
            validate(self.doc)
