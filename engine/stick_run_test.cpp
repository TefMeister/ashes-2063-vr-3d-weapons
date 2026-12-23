// stick_run_test.cpp -- checks the shipped stick_run.h with no game running: whole presses played frame by frame at 72 a second.
#include "stick_run.h"
#include <cstdio>

static int fails = 0, checks = 0;
static void Check(bool ok, const char* what)
{
	checks++;
	if (!ok) fails++;
	printf("  %s  %s\n", ok ? "ok  " : "FAIL", what);
}

struct Player
{
	stickrun::State s;
	double t = 100.0, hz = 72.0;
	bool always = false;
	int switches = 0;
	bool Fast() const { return always || s.running; }
	// hold this for so many seconds; returns whether the player ran in every frame of it
	bool Do(double seconds, bool down, double x, double y)
	{
		bool all = true;
		for (int i = 0, n = int(seconds * hz + 0.5); i < n; i++)
		{
			t += 1.0 / hz;
			if (stickrun::Update(s, down, x, y, t)) { always = !always; switches++; }
			all = all && Fast();
		}
		return all;
	}
};

int main()
{
	{ Player p; p.Do(1, false, 0, 1); Check(!p.Fast(), "stick forward, no click: walks"); }
	{
		Player p; p.Do(1, false, 0, 1);
		Check(p.Do(0.1, true, 0, 1), "a click while pushing forward: runs from the first frame");
		Check(p.Do(5, false, 0, 1), "the click let go, stick still forward: keeps running");
		Check(p.Do(1, false, 0.9, 0.1), "the stick turned to the side: keeps running");
		p.Do(0.05, false, 0, 0); Check(!p.Fast(), "the stick let go: walks");
		p.Do(1, false, 0, 1); Check(!p.Fast(), "forward again without a click: walks");
		Check(p.switches == 0, "a short click never touches always-run");
	}
	{ Player p; p.Do(0.1, true, 0, 0); p.Do(1, false, 0, 1); Check(!p.Fast(), "a click with the stick in the middle: nothing"); }
	{ Player p; p.Do(0.1, true, 0, -1); p.Do(1, false, 0, -1); Check(!p.Fast(), "a click while walking backwards: nothing"); }
	{ Player p; p.Do(0.1, true, 0, 0); p.Do(0.1, true, 0, 1); Check(p.Fast(), "clicked first, pushed forward while it is still in: runs"); }
	{
		Player p; p.Do(0.27, true, 0, 1); Check(p.switches == 0, "held 0.27 s: always-run not touched");
		p.Do(0.06, true, 0, 1); Check(p.switches == 1 && p.always, "held past 0.3 s: always-run on");
		p.Do(3, true, 0, 1); Check(p.switches == 1, "kept in for 3 s more: switched once only");
		p.Do(1, false, 0, 0); Check(p.Do(1, false, 0, 1), "let go of everything, then forward: still runs");
		p.Do(0.1, true, 0, 1); p.Do(1, false, 0, 1); Check(p.always && p.switches == 1, "a short click leaves always-run on");
		p.Do(0.4, true, 0, 1); Check(!p.always && !p.Fast(), "held again: off, and walking at once with the stick still forward");
		p.Do(1, true, 0, 1); p.Do(1, false, 0, 1); Check(!p.Fast(), "and the same press does not start a run afterwards");
		p.Do(0.1, true, 0, 1); Check(p.Fast(), "the next click runs again");
	}
	{ Player p; p.Do(0.4, true, 0, 0); Check(p.always, "held with the stick in the middle: always-run on too"); }
	{ Player p; for (int i = 0; i < 5; i++) { p.Do(0.2, true, 0, 1); p.Do(0.1, false, 0, 1); } Check(p.switches == 0, "five quick clicks do not add up to a hold"); }
	{ Player p; p.hz = 20; p.Do(0.1, true, 0, 1); p.Do(1, false, 0, 1); Check(p.Fast() && p.switches == 0, "at 20 frames a second a click still runs and is no hold"); }
	{ Player p; p.Do(0.1, true, 0, 1); p.Do(0.5, false, 0, 0.26); bool on = p.Fast(); p.Do(0.05, false, 0, 0.24); Check(on && !p.Fast(), "let go is the engine's own dead zone, 0.25"); }
	printf("%d checks, %d failed\n", checks, fails);
	return fails ? 1 : 0;
}
