"""Compare the December 20 position models using stored likelihoods."""
from math import exp, log
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
BATCHES = ('15', '16', '17', '18', '.')
LABELS = ('both-adjacent', 'both-near', 'eight', 'four', 'orth-first', 'weighted')


def read(path):
    return [line.split() for line in path.read_text(encoding='utf-8-sig').splitlines()]


def merge():
    a, b = [read(HERE / f'site{seed}') for seed in (302, 303)]
    with (HERE / 'merged.txt').open('w', encoding='utf-8') as file:
        for x, y in zip(a, b, strict=True):
            assert x[:5] == y[:5]
            print(*x[:5], *((float(i)+float(j))/2 for i,j in zip(x[5:],y[5:],strict=True)), file=file)


def evidence(rows, start, step):
    scores = [sum(log(x) for x in column) for column in zip(*rows, strict=True)]
    peak = max(scores)
    weights = [exp(x-peak) for x in scores]
    mean = sum((start+step*i)*w for i,w in enumerate(weights))/sum(weights)
    return peak+log(step*sum(weights)), mean


def compare(indices):
    print(len(indices), 'plots,', sum(fields[i][1].count('x') for i in indices), 'children')
    results = {}
    for m, name in enumerate(('plant', 'neighbor')):
        results[name] = evidence([parents[m][i] for i in indices], (.114,.048)[m], (.012,.006)[m])
    for m,label in enumerate(LABELS):
        rows = [sites[m*len(fields)+i] for i in indices]
        assert all(r[0]==fields[i][0] and int(r[1])==m and int(r[2])==fields[i][1].count('x')
                   for i,r in zip(indices,rows))
        bad = [int(row[4]) for row in rows if int(row[4])]
        if bad:
            print(label, sum(bad), 'impossible locations across', len(bad), 'plots')
            continue
        for j,kind in enumerate(('rate',) if m==5 else ('fixed','pair','initiator')):
            grid = [list(map(float,r[5+j*80:85+j*80])) for r in rows]
            results[label+'-'+kind] = evidence(grid,.0025,.005)
    ref = results['neighbor'][0]
    norm = sum(exp(z-ref) for z,p in results.values())
    print('model, log evidence relative to neighbor, posterior mean p, weight (%)')
    for label,(z,p) in results.items():
        print(f'{label:24} {z-ref:10.4f} {p:.6f} {100*exp(z-ref)/norm:.8g}')
    odds = exp(ref-results['weighted-rate'][0])
    print(f'pairwise neighbor vs weighted: {odds:.3f} to 1, {100*odds/(1+odds):.4f}%\n')


if __name__ == '__main__':
    if '--merge' in sys.argv:
        merge()
    fields, parents = [], [[],[]]
    for batch in BATCHES:
        folder = HERE.parent/batch
        grids = [read(f) for f in sorted(folder.glob('fitspot*.txt'))]
        for name,grid in read(folder/'spot.in'):
            fields.append((name,grid))
            for m in (0,1):
                parts = [[float(r[5]) for r in g if r[0]==name and int(r[1])==m and r[2]=='0'] for g in grids]
                assert parts and all(len(a)==13 for a in parts)
                parents[m].append([sum(x)/len(x) for x in zip(*parts)])
    sites = read(HERE/'merged.txt')
    assert len(fields)==82 and len(sites)==6*len(fields)
    for sub in (range(82),range(73),range(73,82),
                [i for i,(name,_) in enumerate(fields) if 'ext-' not in name and not name.startswith('D17')]):
        compare(sub)
