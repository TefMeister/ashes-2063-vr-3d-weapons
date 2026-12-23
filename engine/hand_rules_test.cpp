// hand_rules_test.cpp -- checks the shipped hand_rules.h with no game running.
// The accuracy is checked the long way round: shots are fired one by one with their own random numbers, their direction
// is made with the engine's own formula (MapAttackDir), and each is followed to a man-sized target. Nothing of
// hand_rules.h is used on that side except the spread under test.
#include "hand_rules.h"
#include <cstdio>
#include <cstdint>
#include <initializer_list>
#include <limits>

static int fails = 0, checks = 0;
static void Check(bool ok, const char* what)
{
	checks++;
	if (!ok) fails++;
	printf("  %s  %s\n", ok ? "ok  " : "FAIL", what);
}

static uint32_t seed = 2463534242u;
static int Byte() { seed ^= seed << 13; seed ^= seed >> 17; seed ^= seed << 5; return (seed >> 11) & 255; }

// percent of shots that hit a target 2*hw wide and 2*hh tall, `range` units ahead
static double Fire(double spread, double own, double range, double hw, double hh, int shots)
{
	const double rad = 3.14159265358979323846 / 180.0;
	int hits = 0;
	for (int i = 0; i < shots; i++)
	{
		double yaw = own * (Byte() - Byte()) / 255.0 + spread * (Byte() - Byte()) / 255.0;
		double pitch = own * (Byte() - Byte()) / 255.0 + spread * (Byte() - Byte()) / 255.0;
		const double pc = cos(pitch * rad);
		const double d[3] = { pc * cos(yaw * rad), pc * sin(yaw * rad), -sin(pitch * rad) };
		if (d[0] <= 0) continue;
		const double t = range / d[0];
		if (fabs(d[1] * t) <= hw && fabs(d[2] * t) <= hh) hits++;
	}
	return 100.0 * hits / shots;
}

int main()
{
	using namespace handrules;
	const int kShots = 1000000;
	char s[200];

	printf("the hand is off the gun:\n");
	Check(HandIsOff(true, true, false), "hold running, hand tracked, not holding: off");
	Check(!HandIsOff(true, true, true), "holding: not off");
	Check(!HandIsOff(true, false, false), "controller asleep: never counts as letting go");
	Check(!HandIsOff(false, true, false), "hold not running (flat play, setting off): the rules do nothing");

	printf("the accuracy, shot by shot:\n");
	const double wanted[] = { 20, 5, 50, 80 };
	for (double w : wanted)
	{
		const double sp = SpreadFor(w), got = Fire(sp, 0, 512, 16, 28, kShots);
		snprintf(s, sizeof(s), "%.0f%% asked: %.2f degrees each way, %.1f%% of a million shots hit", w, sp, got);
		Check(fabs(got - w) < 0.6, s);
	}
	Check(SpreadFor(100) == 0 && SpreadFor(250) == 0, "100% and more: no spread at all");
	Check(SpreadFor(std::numeric_limits<double>::quiet_NaN()) == 0, "a setting that is not a number: no spread");
	Check(SpreadFor(0) == kWidest && SpreadFor(-5) == kWidest, "0% and less: the widest, never backwards");
	bool falls = true;
	for (int p = 2; p <= 100; p++) if (SpreadFor(p) > SpreadFor(p - 1)) falls = false;
	Check(falls, "more accuracy never means more spread, 1% to 100%");

	printf("one click per press:\n");
	Check(IsNewPress(500, -1), "the first ever");
	Check(!IsNewPress(501, 500) && !IsNewPress(504, 500), "the button still down a tic or a few later: the same press");
	Check(IsNewPress(540, 500), "a second later: a new press");
	Check(IsNewPress(3, 500), "a new map, the clock started again: a new press");

	printf("for the notes, at the default 20%%: hits on a man, by distance and by the gun's own spread\n");
	const double sp = SpreadFor(20);
	const double guns[] = { 1, 2, 4, 7 };
	const char* names[] = { "musket 1", "FAL 2", "pump shotgun 4", "sawed-off 7" };
	for (int g = 0; g < 4; g++)
	{
		printf("    %-15s", names[g]);
		for (double r : { 128.0, 256.0, 512.0, 1024.0 })
			printf("  %4.0fm: %3.0f%% (both hands %3.0f%%)", r / 34, Fire(sp, guns[g], r, 16, 28, 200000), Fire(0, guns[g], r, 16, 28, 200000));
		printf("\n");
	}
	printf("%s: %d checks, %d failed\n", fails ? "FAIL" : "PASS", checks, fails);
	return fails ? 1 : 0;
}
