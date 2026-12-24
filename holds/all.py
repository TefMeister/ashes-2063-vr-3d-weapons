"""All guns at once, five at a time:  python all.py <out folder>"""
import subprocess, sys, os
from concurrent.futures import ThreadPoolExecutor
import specs
here = os.path.dirname(os.path.abspath(__file__))
def one(n):
    r = subprocess.run([sys.executable, os.path.join(here, "fit_holds.py"), sys.argv[1], n], capture_output=True, text=True, cwd=here)
    return (r.stdout + r.stderr[-600:]).strip().splitlines()[-1]
with ThreadPoolExecutor(9) as ex:
    names = sys.argv[2:] or list(specs.GUNS)
    for line in ex.map(one, names):
        print(line, flush=True)

