"""Exact probabilities for one rare B, only AB valid, no cap or landing constraint."""
from functools import lru_cache
from itertools import combinations


def probability(grid, model, p):
    flowers = {(x, y): c for y, row in enumerate(grid.split('/'))
               for x, c in enumerate(row) if c != '.'}
    assert list(flowers.values()).count('B') == 1
    assert model in ('E4', 'M3')

    @lru_cache(None)
    def visit(active):
        if len(active) < 2:
            return 0.
        neighbors = {i: [] for i in active}
        for i, j in combinations(active, 2):
            if max(abs(i[0]-j[0]), abs(i[1]-j[1])) == 1:
                neighbors[i].append(j)
                neighbors[j].append(i)
        # The first surviving edge of a random permutation is uniform.
        # Each failure removes the initiator and hence the just-tested edge.
        count = sum(map(len, neighbors.values()))
        if not count:
            return 0.
        result = 0.
        for i, near in neighbors.items():
            fail = visit(active - {i})
            if not near:
                if model == 'M3':
                    result += fail / len(active)
                continue
            denom = count if model == 'E4' else len(active) * len(near)
            for j in near:
                q = p if flowers[i] != flowers[j] else 0.
                result += (q + (1-q)*fail) / denom
        return result
    return visit(frozenset(flowers))


if __name__ == '__main__':
    grids = ['AB', 'ABA', 'A.A/.B./A..', 'A.A/.B./A.A', 'AAA/ABA/AA.', 'AAA/ABA/A.A']
    for model, p in [('E4', .44), ('M3', .414)]:
        values = [probability(g, model, p) for g in grids]
        assert abs(values[0]-p) < 1e-10
        if model == 'E4':
            for k in range(1, 5):
                assert abs(values[k-1]-p*sum(((1-p)/2)**j for j in range(k))) < 1e-10
        print(model, [round(v, 6) for v in values])
