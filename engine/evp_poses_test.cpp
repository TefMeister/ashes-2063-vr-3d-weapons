// evp_poses_test.cpp -- checks engine/evp_poses.h (finger poses and the reload under the window's slider) without the game.
// Run: run_evp_poses_test.bat
#include "evp_poses.h"

#include <cstdio>
#include <fstream>
#include <thread>

static int fails = 0, n = 0;
static void check(bool ok, const char* what) { n++; if (!ok) fails++; std::printf("%s  %s\n", ok ? "pass" : "FAIL", what); }
static double apart(brg::Vec a, brg::Vec b) { return brg::len(a - b); }
static bool near(double a, double b, double e = 1e-9) { return std::fabs(a - b) < e; }
static void put(const std::filesystem::path& p, const std::string& t) { std::ofstream f(p, std::ios::binary | std::ios::trunc); f << t; }

int main()
{
	using brg::vec;
	// ---- a pose file, both hands ----
	const std::string pose = "{\"joints\":{\"L_IndexF1\":[1,2,3],\"L_Thumb3\":[4,5,6],\"R_IndexF1\":[-1,2,-3]}}";
	hho::Bends l = evpo::none(), r = evpo::none();
	check(evpo::ReadPose(pose, true, l) && near(l.a[1][0][0], 3) && near(l.a[1][0][1], 2) && near(l.a[1][0][2], 1), "left: rotate = twist, separate = spread, curl = curl");
	check(near(l.a[0][2][0], 6) && near(l.a[2][0][0], 0), "the thumb's last joint, and a finger the file does not name keeps its own");
	check(evpo::ReadPose(pose, false, r) && near(r.a[1][0][0], 3) && near(r.a[1][0][1], 2) && near(r.a[1][0][2], 1), "right: the same finger with the two signs turned");
	check(!evpo::ReadPose("{\"joints\":{}}", true, l) && !evpo::ReadPose("{\"a\":1}", true, l), "a file without a finger is no pose");
	{
		auto node = evpz::Parse("{\"a\":" + evpo::Joints(r, false) + "}");
		const evpz::Node* a = node ? node->Kid("a") : nullptr;
		check(a && a->list.size() == 45 && near(a->list[0]->num, -1) && near(a->list[1]->num, 2) && near(a->list[2]->num, -3), "told back: 45 numbers, the index finger first, in the file's own signs");
		check(a && a->list.size() == 45 && near(a->list[36]->num, 0), "...and the thumb last");
	}

	// ---- the reload's order ----
	hho::Book book;
	const int guns = book.Add("{\"classes\":{\"Gun\":\"g\"},\"guns\":{\"g\":{\"reload\":{\"pics\":[\"AAAAA\",\"AAAAB\",\"AAAAC\",\"AAAAB\"],\"tics\":[10,10,20,20],\"alias\":{\"BBBB\":\"AAAA\",\"AAAAX\":\"AAAAC\"}}}}}");
	const hho::Gun* g = book.Find("gun");
	check(guns == 1 && g && g->reload.Ok(), "the order is read");
	if (g)
	{
		check(g->reload.At(0) == "AAAAA" && g->reload.At(9.9) == "AAAAA" && g->reload.At(10) == "AAAAB" && g->reload.At(60) == "AAAAB", "a step is the picture that plays then");
		check(near(g->reload.Of("AAAAB", 0), 10) && near(g->reload.Of("AAAAB", 20), 40), "a picture that comes twice: the one still ahead");
		check(near(g->reload.Of("BBBBC", 0), 20) && near(g->reload.Of("AAAAX", 0), 20), "the other picture set of the same reload, and a single picture for another");
		check(g->reload.Of("ZZZZA", 0) < 0 && g->reload.Of("BBBBZ", 0) < 0, "a picture of no reload");
	}

	// ---- the keys ----
	auto tracks = evpz::Parse("{\"77\":{\"reload\":{\"steps\":60,\"keys\":[{\"at\":60,\"pos\":[0,0,0]},{\"at\":0,\"pos\":[0,0,0]},{\"at\":20,\"pos\":[0.01,0.02,0.03],\"rot\":[0,10,0]}]}}}");
	const auto keys = evpo::ReadKeys(tracks.get(), 77, "reload");
	check(keys.size() == 3 && near(keys[0].at, 0) && near(keys[1].at, 20) && near(keys[2].at, 60), "the keys, in order");
	check(evpo::ReadKeys(tracks.get(), 5, "reload").empty() && evpo::ReadKeys(nullptr, 77, "reload").empty(), "another weapon has none");
	hho::Place p; p.p = vec(0.1, 0.2, 0.3);
	check(apart(evpo::Nudged(p, keys, 20).p, vec(0.09, 0.22, 0.27)) < 1e-9, "on a key: moved left, up and forward as the window means it");
	check(apart(evpo::Nudged(p, keys, 10).p, vec(0.095, 0.21, 0.285)) < 1e-9 && apart(evpo::Nudged(p, keys, 60).p, p.p) < 1e-9, "half way to it half as much, and nothing at the end");
	const brg::Basis b = bbn::to_basis(evpo::Nudged(p, keys, 20).q);
	check(near(b.z.x, std::sin(10 * brg::kPi / 180), 1e-6), "turned about the weapon's up line");
	check(apart(evpo::Nudged(p, {}, 20).p, p.p) < 1e-9, "no keys: the hand's own place");

	// ---- fingers over a move ----
	hho::Bends own = evpo::none(), ten = evpo::none();
	own.a[1][0][0] = 5; ten.a[1][0][0] = 10;
	check(near(evpo::LaidOver(own, {}, 20).a[1][0][0], 5), "no poses: the move's own fingers");
	check(near(evpo::LaidOver(own, { { 20, ten } }, 20).a[1][0][0], 15) && near(evpo::LaidOver(own, { { 20, ten } }, 10).a[1][0][0], 10) && near(evpo::LaidOver(own, { { 20, ten } }, 60).a[1][0][0], 5),
		"a pose at one key: whole there, half on the way, gone at the end");
	check(near(evpo::LaidOver(own, { { 40, evpo::none() }, { 20, ten } }, 30).a[1][0][0], 10), "between two posed keys: half of each");

	// ---- the files ----
	const auto dir = std::filesystem::temp_directory_path() / "ashes_evpo_test_files";
	std::error_code ec;
	std::filesystem::remove_all(dir, ec);
	std::filesystem::create_directories(dir / "evp"); std::filesystem::create_directories(dir / "hand_poser" / "guns");
	evpo::Files f;
	f.SetProgramFolder(dir);
	check(!f.Poll(1) && !f.Said().here, "no window: nothing is said");
	put(dir / "evp" / "evp.json", "{\"puppet\":true,\"fly\":false,\"lg\":true,\"move\":\"reload\",\"zone\":\"grip\",\"step\":20,\"show_spot\":{\"hand\":\"l\",\"spot\":\"free\"}}");
	check(f.Poll(2) && f.Said().Reload() && f.Said().lg && f.Said().zone == "grip" && near(f.Said().step, 20) && f.Said().showHand == "l" && f.Said().showSpot == "free", "the window's word is read");
	put(dir / "evp" / "evp.json", "{\"puppet\":true,\"mo");
	f.Poll(3);
	check(f.Said().Reload() && near(f.Said().step, 20), "a half-written file: the last word stands");
	check(f.Pose("Gun @ free", true, 3) == nullptr, "no pose file: none");
	put(dir / "hand_poser" / "guns" / "Gun @ free.json", pose);
	const int rev = f.Rev();
	const hho::Bends* got = f.Pose("Gun @ free", true, 4);
	check(got && near(got->a[1][0][0], 3) && f.Rev() > rev, "a new pose file is taken up while the game runs");
	put(dir / "evp" / "tracks.json", "{\"77\":{\"reload\":{\"keys\":[{\"at\":0,\"pos\":[0,0,0]}]}}}");
	f.Poll(5);
	check(evpo::ReadKeys(f.Tracks(), 77, "reload").size() == 1, "the keys file too");
	std::filesystem::remove(dir / "hand_poser" / "guns" / "Gun @ free.json", ec);
	check(f.Pose("Gun @ free", true, 6) == nullptr, "a pose taken away is gone");
	std::filesystem::last_write_time(dir / "evp" / "evp.json", std::filesystem::file_time_type::clock::now() - std::chrono::seconds(5), ec);
	check(f.Poll(7) && !f.Said().here && !f.Said().Reload(), "the window gone: the hand is the player's again");
	std::filesystem::remove_all(dir, ec);

	{	// the handgun: after the slide is home the pictures of the beginning play once more, and no hand goes back to the magazine
		hho::Book book;
		book.Add("{\"guns\":{\"g\":{\"reload\":{\"pics\":[\"AAAAF\",\"AAAAH\",\"AAAAT\",\"AAAAF\"],\"tics\":[1,1,1,1],\"done\":\"AAAAT\"}}},\"classes\":{\"G\":\"g\"}}");
		const hho::Gun* g = book.Find("G");
		check(g != nullptr && g->reload.Holds("AAAAF", 1) == "AAAAF" && g->reload.Holds("AAAAH", 16) == "AAAAH", "before the reload's work is done every picture has its own hold");
		check(g != nullptr && g->reload.Holds("AAAAF", 46) == "AAAAT" && g->reload.Holds("AAAAF", 0) == "AAAAF", "after it the hands stay on the gun; the next reload starts fresh");
	}
	std::printf("%d of %d passed\n", n - fails, n);
	return fails ? 1 : 0;
}
