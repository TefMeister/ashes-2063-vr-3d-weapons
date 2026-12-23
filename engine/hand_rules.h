// hand_rules.h -- what a gun may do while the off hand is off it: the numbers, with no engine in them.
// Tefa's Ashes hand rules, 2026-12-17: a long gun fired without the left hand on it has "20% accuracy" (ASH-058), and
// "reload can only happen when both hands are on the gun" (ASH-060). The engine's side is p_handrules.cpp.
// Tested by hand_rules_test.cpp (run_hand_rules_test.bat), no game needed.
#pragma once
#include <cmath>

namespace handrules
{
	// "20% accuracy" needs a target and a distance to mean anything. A man in Ashes is about 32 units wide and 56 tall
	// (PistolThug: radius 15, height 58), and 512 units is 15 m at the engine's 34 units to the metre.
	static const double kManHalfWidth = 16.0;
	static const double kManHalfHeight = 28.0;
	static const double kRange = 512.0;
	static const double kWidest = 60.0;			// degrees; a setting near 0 % stops here instead of firing backwards

	// ---- is the off hand off the gun? Only when the hold is running, the hand is tracked, and it is not holding. A
	// controller that is asleep or out of sight never counts as letting go: that would lock the reload. ----
	inline bool HandIsOff(bool holdRuns, bool offHandTracked, bool offHandHolds)
	{
		return holdRuns && offHandTracked && !offHandHolds;
	}

	// ---- the chance that one axis of a shot stays within `edge` degrees, when the spread is Doom's own (one random
	// byte minus another: a triangle, most likely in the middle, zero at `spread`). ----
	inline double AxisChance(double edge, double spread)
	{
		if (spread <= edge) return 1.0;
		const double miss = 1.0 - edge / spread;
		return 1.0 - miss * miss;
	}

	// ---- how many percent of well-aimed shots hit the man, with this spread each way (degrees) ----
	inline double AccuracyFor(double spread)
	{
		const double kDeg = 180.0 / 3.14159265358979323846;
		const double ax = std::atan(kManHalfWidth / kRange) * kDeg;
		const double ay = std::atan(kManHalfHeight / kRange) * kDeg;
		return 100.0 * AxisChance(ax, spread) * AxisChance(ay, spread);
	}

	// ---- the other way round: the spread that gives this accuracy. 100 % and more: none. ----
	inline double SpreadFor(double accuracyPercent)
	{
		if (!(accuracyPercent < 100.0)) return 0.0;		// also a setting that is not a number
		if (AccuracyFor(kWidest) >= accuracyPercent) return kWidest;
		double lo = 0.0, hi = kWidest;
		for (int i = 0; i < 60; i++)
		{
			const double mid = 0.5 * (lo + hi);
			if (AccuracyFor(mid) > accuracyPercent) lo = mid; else hi = mid;
		}
		return 0.5 * (lo + hi);
	}

	// ---- a refusal repeats every tic while the button stays down; only the first one of a press is worth a click ----
	static const int kNewPressGap = 10;			// tics
	inline bool IsNewPress(int nowTic, int lastRefusedTic)
	{
		return lastRefusedTic < 0 || nowTic < lastRefusedTic || nowTic - lastRefusedTic > kNewPressGap;
	}
}
