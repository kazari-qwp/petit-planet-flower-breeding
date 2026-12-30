"""Exact expected offspring. Same species, only AB valid, free space, no caps."""
from functools import lru_cache

def expected(grid, model, p, axial=False):
    cells = {(x,y): c for y,row in enumerate(grid.split('/'))
             for x,c in enumerate(row) if c != '.'}

    @lru_cache(None)
    def visit(active):
        if len(active)<2:
            return 0.
        total=0.
        for i in active:
            rest=active-{i}
            near=[j for j in rest if max(abs(i[0]-j[0]),abs(i[1]-j[1]))==1
                  and (model!='M0' or cells[i]!=cells[j])]
            if axial:
                near=[j for j in near if i[0]==j[0] or i[1]==j[1]] or near
            if not near:
                total+=visit(rest)
                continue
            for j in near:
                q=p if cells[i]!=cells[j] else 0.
                both=visit(rest-{j})
                fail=visit(rest) if model=='M3' else both
                total+=(q*(1+both)+(1-q)*fail)/len(near)
        return total/len(active)
    return visit(frozenset(cells))

if __name__=='__main__':
    for model,p,ax in [('M0',.46783,False),('M1',.60192,False),
                       ('M3',.40816,False),('M3',.45390,True)]:
        def calc(grid):
            return expected(grid,model,p,ax)
        assert abs(calc('AB')-p)<1e-10
        print(model,ax,*(round(t,4) for t in
              (calc('AAA/ABA/AA.'),calc('AAA/ABA/A.A'),4*calc('AB'),2*calc('ABBA'))))
