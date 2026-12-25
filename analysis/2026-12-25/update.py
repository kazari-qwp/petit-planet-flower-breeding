from pathlib import Path
from runpy import run_path

here = Path(__file__).resolve().parent
stats = run_path(str(here.parent / '2026-12-23' / 'update.py'), init_globals={'cutoff': here.name})
k, n = stats['k'], stats['n']
print('30% vs 1/3', 1 / (1 + ((1/3)/.3)**k * ((2/3)/.7)**(n-k)))
