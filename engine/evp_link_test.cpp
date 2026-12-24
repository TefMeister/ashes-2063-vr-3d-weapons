// evp_link_test.cpp -- checks engine/evp_link.h (the link to the Enhanced VR Presence window) without the game.
// Run: run_evp_link_test.bat   (prints one line per check and "ALL PASS" or the number that failed)
#include "evp_link.h"

#include <cstdio>
#include <thread>

static int fails = 0, n = 0;
static void check(bool ok, const char* what)
{
	n++;
	if (!ok) fails++;
	std::printf("%s  %s\n", ok ? "pass" : "FAIL", what);
}

static void put(const std::filesystem::path& f, const char* text)
{
	std::ofstream o(f, std::ios::binary | std::ios::trunc);
	o << text;
}

static std::string get(const std::filesystem::path& f)
{
	std::ifstream i(f, std::ios::binary);
	std::stringstream ss;
	ss << i.rdbuf();
	return ss.str();
}

int main()
{
	namespace fs = std::filesystem;
	const fs::path root = fs::temp_directory_path() / "ashes_evp_link_test";
	std::error_code ec;
	fs::remove_all(root, ec);
	fs::create_directories(root);

	// the small text helpers
	bool b = false;
	check(evp::FindBool("{\"puppet\":false,\"fly\": true,\"lg\":false}", "fly", &b) && b, "fly true is read");
	check(evp::FindBool("{\"fly\":false}", "fly", &b) && !b, "fly false is read");
	check(!evp::FindBool("{\"fl", "fly", &b), "a half-written file gives no word");
	check(evp::GunNumber("") == 0 && evp::GunNumber("Revolver") != 0 && evp::GunNumber("Revolver") == evp::GunNumber("revolver")
		&& evp::GunNumber("Revolver") != evp::GunNumber("Shotgun") && (evp::GunNumber("Revolver") & 0x80000000u) == 0,
		"a weapon's number: 0 for none, the same whatever the capitals, different per weapon, fits a plain int");

	// a pose: no turn, then a quarter turn to the left about up
	const float still[3][4] = { {1, 0, 0, 0.1f}, {0, 1, 0, 1.6f}, {0, 0, 1, -0.2f} };
	evp::Pose p = evp::FromMatrix(still);
	check(p.ok && std::fabs(p.p[1] - 1.6) < 1e-6 && std::fabs(p.q[3] - 1) < 1e-9 && std::fabs(p.q[1]) < 1e-9, "a pose with no turn: place kept, turn 0 0 0 1");
	const float left[3][4] = { {0, 0, 1, 0}, {0, 1, 0, 0}, {-1, 0, 0, 0} };
	p = evp::FromMatrix(left);
	check(std::fabs(p.q[1] - 0.70711) < 1e-4 && std::fabs(p.q[3] - 0.70711) < 1e-4 && std::fabs(p.q[0]) < 1e-9, "a quarter turn about up: 0 0.707 0 0.707");

	// the link: the folder is made, nothing is written while the window is away
	evp::Link link;
	link.SetProgramFolder(root.u8string());
	const fs::path dir = root / "evp";
	check(fs::is_directory(dir), "the evp folder is made beside the program");
	evp::State st;
	st.gunname = "Rev\"olver";
	st.head_kept = evp::FromMatrix(still);
	st.rhand = evp::FromMatrix(left);
	link.Poll(1.0);
	check(!link.AppHere() && !link.Fly() && !link.Write(1.0, st) && !fs::exists(dir / "evp_state.json"), "no evp.json: the window is away, no state file is written");

	// the window appears and asks for the fly camera
	put(dir / "evp.json", "{\"puppet\":false,\"fly\":true}");
	check(link.Poll(2.0) && link.AppHere() && link.Fly(), "a fresh evp.json with fly true: the window is there, fly ON, and the change is reported");
	check(!link.Poll(2.01), "looked at no more often than every 50 ms");
	check(!link.Poll(2.2), "no change, nothing to report");
	st.fly = true;
	check(link.Write(2.2, st), "the state file is written while the window is there");
	const std::string text = get(dir / "evp_state.json");
	check(text.find("\"game\":\"ashes-2063\"") != std::string::npos && text.find("\"fly\":true") != std::string::npos
		&& text.find("\"gunname\":\"Rev\\\"olver\"") != std::string::npos && text.find("\"tabs\":[\"freeze\",\"game\",\"zones\",\"poses\"]") != std::string::npos
		&& text.find("\"cam_w\":[0.1000,1.6000,-0.2000,") != std::string::npos && text.find("\"hmd_room\":[") != std::string::npos
		&& text.find("\"rhand_w\":[") != std::string::npos && text.find("\"lhand_w\"") == std::string::npos
		&& text.find("\"spots\":[],\"zones\":[]}") != std::string::npos
		&& text.back() == '\n' && text[text.size() - 2] == '}',
		"the state file: the game, fly, the weapon's name with its quote escaped, the tabs, the head twice, the right hand, no left hand when there is none");
	check(!link.Write(2.3, st) && link.Write(2.5, st) && link.Writes() == 2, "written four times a second, not more");

	// a half-written evp.json keeps the last word; fly false switches off
	put(dir / "evp.json", "{\"pupp");
	link.Poll(3.0);
	check(link.AppHere() && link.Fly(), "a half-written evp.json: the last word stands");
	put(dir / "evp.json", "{\"fly\":false}");
	check(link.Poll(3.1) && link.AppHere() && !link.Fly(), "fly false: off, the window still there");

	// the window goes: its file gets old
	put(dir / "evp.json", "{\"fly\":true}");
	link.Poll(3.2);
	check(link.Fly(), "fly on again");
	fs::last_write_time(dir / "evp.json", fs::file_time_type::clock::now() - std::chrono::seconds(5));
	check(link.Poll(3.3) && !link.AppHere() && !link.Fly() && !link.Write(9.0, st), "an evp.json older than two seconds: the window is gone, fly off by itself, no more state files");

	fs::remove_all(root, ec);
	if (fails) std::printf("%d of %d FAILED\n", fails, n); else std::printf("ALL PASS (%d checks)\n", n);
	return fails ? 1 : 0;
}
