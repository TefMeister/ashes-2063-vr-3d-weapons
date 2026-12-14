"""One worker for the overnight run (2026-12-15): takes jobs from a queue file one after another, so the graphics card
never waits while the next picture sheets are chosen.
Usage: python overnight_queue.py <queue.txt>
Each line of the queue: the arguments for overnight_make.py, separated by " | " (folder | mode | size | [kind |] names...).
Lines already run are listed in <queue>.done; a line "STOP" ends the worker; an empty queue is checked every 20 s."""
import os, sys, time, subprocess

Q = sys.argv[1]
DONE = Q + ".done"
MAKE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "overnight_make.py")
while True:
    done = open(DONE, encoding="utf-8").read().splitlines() if os.path.exists(DONE) else []
    todo = [l.strip() for l in open(Q, encoding="utf-8").read().splitlines() if l.strip() and not l.startswith("#")]
    nxt = next((l for l in todo if l not in done), None)
    if nxt == "STOP":
        print("STOP", flush=True); break
    if nxt is None:
        time.sleep(20); continue
    args = [a.strip() for a in nxt.split(" | ")]
    args = args[:-1] + args[-1].split()          # the last field holds the names, space-separated
    print(time.strftime("%H:%M:%S"), "RUN", nxt, flush=True)
    subprocess.run([sys.executable, MAKE] + args)
    with open(DONE, "a", encoding="utf-8") as f:
        f.write(nxt + "\n")
    print(time.strftime("%H:%M:%S"), "DONE", nxt, flush=True)
