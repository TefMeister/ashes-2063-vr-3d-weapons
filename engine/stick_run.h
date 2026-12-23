// stick_run.h -- running by a click of the movement stick: the rule, with no engine in it.
// Tefa: "run with a lthumb click while holding LS forward, let go to walk, hold 0.3 sec to always run" (ASH-068).
// The engine's side is in gl_openvr.cpp (VR_StickRuns). Tested by stick_run_test.cpp (run_stick_run_test.bat), no game needed.
#pragma once
#include <cmath>

namespace stickrun
{
	static const double kForward = 0.30;		// how far forward the stick must be for a click to mean "run"
	static const double kLetGo = 0.25;			// the stick is let go below this (the engine's own dead zone)
	static const double kHold = 0.30;			// seconds the click is held to switch "always run"

	struct State
	{
		bool wasDown = false;
		bool counted = false;		// this press has already switched "always run": it does nothing more until it is let go
		bool running = false;		// running until the stick is let go
		double downSince = 0;
	};

	// One frame: is the stick clicked in, where is it (x right, y forward, -1..1), the time in seconds.
	// Returns true when "always run" is to be switched over. s.running says whether to run right now.
	inline bool Update(State& s, bool down, double x, double y, double now)
	{
		bool switchAlways = false;
		if (!down) s.counted = false;
		else
		{
			if (!s.wasDown) s.downSince = now;
			if (!s.counted)
			{
				if (now - s.downSince >= kHold)
				{
					// "always run" decides from here on: switched off means walking at once, stick still forward
					s.counted = switchAlways = true;
					s.running = false;
				}
				else if (y > kForward) s.running = true;		// also when the push comes just after the click
			}
		}
		if (std::sqrt(x * x + y * y) < kLetGo) s.running = false;
		s.wasDown = down;
		return switchAlways;
	}
}
