"""Cubes-only rebuild lines for every model an overnight queue has made, so all end up built by the same final tools
(2026-12-15: the cube makers were fixed a dozen times while the queue ran).
Usage: python overnight_rebuild_lines.py <queue.txt> <pass number> [--append]
Reads every line of the queue (done or not), takes for each model name the LAST line that names it (its options:
--dim, --turn, --fixturn, height or length, kind), keeps only models whose 3D model (.glb) exists, and writes one
line per folder and option set, marked with "--tol | <30 + pass>" so the line text is new (--tol only matters when
the 3D model is missing, which these are not). Prints the lines; --append adds them to the queue."""
import os, sys

Q, PASS = sys.argv[1], int(sys.argv[2])
lines = [l.strip() for l in open(Q, encoding="utf-8").read().splitlines() if l.strip() and not l.startswith("#")]
OPTS = ("--tol", "--cells", "--turn", "--fixturn", "--trimfloor", "--break", "--pipe", "--dim")
last = {}                                    # (folder, name) -> (mode, options, positional)
order = []
for l in lines:
    a = [x.strip() for x in l.split(" | ")]
    if len(a) < 3:
        continue
    folder, mode, rest = a[0], a[1], a[2:]
    names = rest[-1].split()
    rest = rest[:-1]
    opts, pos, i = [], [], 0
    while i < len(rest):
        if rest[i] == "--flip":                 # a flag without a value
            opts.append("--flip"); i += 1
        elif rest[i] in OPTS:
            if rest[i] not in ("--tol", "--pipe"):
                opts += [rest[i], rest[i + 1]]
            i += 2
        else:
            pos.append(rest[i]); i += 1
    for n in names:
        if (folder, n) not in last:
            order.append((folder, n))
        last[(folder, n)] = (mode, tuple(opts), tuple(pos))
groups = {}
for folder, n in order:
    if not os.path.exists(os.path.join(folder, n + ".glb")):
        continue
    mode, opts, pos = last[(folder, n)]
    groups.setdefault((folder, mode, opts, pos), []).append(n)
out = []
for (folder, mode, opts, pos), names in groups.items():
    out.append(" | ".join([folder, mode, "--tol", str(30 + PASS)] + list(opts) + list(pos) + [" ".join(names)]))
print("\n".join(out))
print(len(out), "lines,", sum(len(v) for v in groups.values()), "models", file=sys.stderr)
if "--append" in sys.argv:
    with open(Q, "a", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")
