// evp_zones_test.cpp -- checks engine/evp_zones.h (the zone files, the body's turn, in a zone or not) without the game.
// Run: run_evp_zones_test.bat
#include "evp_zones.h"

#include <cstdio>

static int fails = 0, n = 0;
static void check(bool ok, const char* what)
{
	n++;
	if (!ok) fails++;
	std::printf("%s  %s\n", ok ? "pass" : "FAIL", what);
}
static bool near(double a, double b) { return std::fabs(a - b) < 1e-9; }
static void put(const std::filesystem::path& f, const char* text)
{
	std::ofstream o(f, std::ios::binary | std::ios::trunc);
	o << text;
}

int main()
{
	namespace fs = std::filesystem;

	// the reader
	auto all = evpz::Parse("{\"default\": {\"grip\": {\"x\": 0.01, \"y\": 0.02, \"z\": 0.30, \"r\": 0.12}, \"note\": [1, {\"a\": true}, \"t\"]},"
		" \"77\": {\"grip\": {\"r\": 0.08}}, \"88\": {\"grip\": {\"x\": -0.05, \"y\": 0, \"z\": 0.2}}, \"99\": {\"grip\": {\"x\": 1}} }");
	check(all != nullptr, "the window's json is read (objects, numbers, a list and a yes/no stepped over)");
	check(evpz::Parse("{\"default\": {\"grip\": {\"x\": 0.0") == nullptr, "a half-written file is refused whole");
	check(evpz::Parse("[1,2]") == nullptr && evpz::Parse("") == nullptr, "anything that is not an object is refused");

	// the lookup rule
	evpz::Zone built;
	built.z = 0.25; built.y = 0.02; built.r = 0.10;
	evpz::Zone z = evpz::Lookup(nullptr, 5, "grip", built);
	check(near(z.z, 0.25) && near(z.r, 0.10) && !z.fromFile, "no file: the built-in numbers");
	z = evpz::Lookup(all.get(), 5, "grip", built);
	check(near(z.x, 0.01) && near(z.z, 0.30) && near(z.r, 0.12) && z.fromFile, "a weapon without an entry takes \"default\"");
	z = evpz::Lookup(all.get(), 77, "grip", built);
	check(near(z.z, 0.30) && near(z.r, 0.08), "a weapon's own size wins, its place stays the default's");
	z = evpz::Lookup(all.get(), 88, "grip", built);
	check(near(z.x, -0.05) && near(z.z, 0.2) && near(z.r, 0.12), "a weapon's own place wins, its size stays the default's");
	z = evpz::Lookup(all.get(), 99, "grip", built);
	check(near(z.x, 0.01) && near(z.z, 0.30), "a place with only one of its three numbers is not taken");
	z = evpz::Lookup(all.get(), 5, "well", built);
	check(near(z.z, 0.25) && !z.fromFile, "a zone the file does not name: the built-in numbers");

	// the files
	const fs::path dir = fs::temp_directory_path() / "ashes_evp_zones_test";
	std::error_code ec;
	fs::remove_all(dir, ec);
	fs::create_directories(dir);
	evpz::Files f;
	f.SetFolder(dir);
	check(!f.Poll(1.0) && f.Zones() == nullptr && f.Open().empty(), "no files: no zones, no open row");
	put(dir / "zones.json", "{\"default\": {\"grip\": {\"x\": 0, \"y\": 0, \"z\": 0.4, \"r\": 0.2}}}");
	put(dir / "zones_open.json", "{ \"key\": \"grip\", \"t\": 1 }");
	check(f.Poll(2.0) && f.Zones() != nullptr && f.Open() == "grip" && f.Reads() == 1, "both files there: zones read once, the open row is grip");
	check(!f.Poll(2.01), "looked at no more often than every 50 ms");
	check(!f.Poll(2.2) && f.Reads() == 1, "an unchanged zones.json is not read again");
	put(dir / "zones_open.json", "{ \"ke");
	f.Poll(2.4);
	check(f.Open() == "grip", "a half-written zones_open.json: the last word stands");
	put(dir / "zones_open.json", "{ \"key\": \"\", \"t\": 2 }");
	f.Poll(2.6);
	check(f.Open().empty(), "an empty key: no row open");
	put(dir / "zones_open.json", "{ \"key\": \"right_hip\", \"t\": 3 }");
	f.Poll(2.8);
	check(f.Open() == "right_hip", "the hip's row opens");
	fs::last_write_time(dir / "zones_open.json", fs::file_time_type::clock::now() - std::chrono::seconds(6));
	f.Poll(3.0);
	check(f.Open().empty(), "a zones_open.json older than three seconds: no row open");
	fs::remove(dir / "zones.json", ec);
	check(f.Poll(3.2) && f.Zones() == nullptr, "zones.json taken away: back to no zones, and that is reported");
	fs::remove_all(dir, ec);

	// the body's turn
	check(near(evpz::FollowYaw(0, 20, 35), 0), "the head turned 20 degrees: the body stays");
	check(near(evpz::FollowYaw(0, 50, 35), 15), "the head turned 50: the body follows to 35 behind it");
	check(near(evpz::FollowYaw(0, -90, 35), -55), "the same to the other side");
	check(near(evpz::FollowYaw(170, -170, 35), 170), "across the back (170 to -170 is 20 degrees): the body stays");
	check(near(evpz::FollowYaw(170, -120, 35), -155), "across the back and past the slack: the body follows the short way");

	// in a zone or not
	check(evpz::Inside(false, 0.14, 0.15) && !evpz::Inside(false, 0.16, 0.15), "outside: in at the size");
	check(evpz::Inside(true, 0.16, 0.15) && !evpz::Inside(true, 0.18, 0.15), "inside: out only a little past the size");

	// the off hand's hold on the weapon
	check(!evpz::GripHold(false, false, false, false), "hand away, never held: no hold");
	check(evpz::GripHold(false, true, false, false), "hand in the grip zone: the hold starts");
	check(evpz::GripHold(true, false, false, false), "held, hand gone from the zone: the hold stays");
	check(!evpz::GripHold(true, true, true, false), "the let-go button: no hold, even in the zone");
	check(!evpz::GripHold(false, false, false, false), "button up again away from the zone: still no hold");
	check(evpz::GripHold(false, false, false, true), "always: the hold is back the moment the button is up");
	check(!evpz::GripHold(true, true, true, true), "always: the button still lets go");

	if (fails) std::printf("%d of %d FAILED\n", fails, n); else std::printf("ALL PASS (%d checks)\n", n);
	return fails ? 1 : 0;
}
