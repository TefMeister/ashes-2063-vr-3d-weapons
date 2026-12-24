// hand_holds_test.cpp -- checks engine/hand_holds.h (the hands on the weapon) without the game.
// Run: run_hand_holds_test.bat [HANDHOLD.json]   (with a file: also that every gun in it can be read)
#include "hand_holds.h"

#include <cstdio>
#include <fstream>
#include <sstream>

static int fails = 0, n = 0;
static void check(bool ok, const char* what)
{
	n++;
	if (!ok) fails++;
	std::printf("%s  %s\n", ok ? "pass" : "FAIL", what);
}
static double apart(brg::Vec a, brg::Vec b) { return brg::len(a - b); }
static double turned(hho::Quat a, hho::Quat b) { const double d = std::fabs(a.x * b.x + a.y * b.y + a.z * b.z + a.w * b.w); return 2 * std::acos(d > 1 ? 1 : d) * 180 / brg::kPi; }

static std::string many(double v) { std::ostringstream o; o << "["; for (int i = 0; i < 45; ++i) o << (i ? "," : "") << v + i * 0.1; o << "]"; return o.str(); }

int main(int argc, char** argv)
{
	using brg::vec;
	const std::string text = "{\"free\":{\"pos\":[0.02,-0.12,0.05],\"rot\":[10,20,30],\"open\":" + many(1) + ",\"shut\":" + many(50) + "},"
		"\"classes\":{\"Glock\":\"pistol\"},"
		"\"guns\":{\"pistol\":{\"keep\":1,\"r\":{\"pos\":[0,-0.1,0.05],\"rot\":[0,0,0],\"bends\":" + many(10) + "},\"l\":{\"pos\":[-0.05,-0.1,-0.2],\"rot\":[0,90,0],\"bends\":" + many(20) + "},"
		"\"bends\":{\"mag\":" + many(30) + "},\"frames\":{\"GLKEB\":{\"r\":[0,-0.09,0.06,2,0,0]},\"GLKEF\":{\"l\":[0,-0.3,0,0,0,0],\"lb\":\"mag\",\"snap\":1},\"GLKEG\":{\"r\":[0,-0.2,0,0,0,0],\"rb\":\"mag\",\"l\":[0,-0.31,0,0,0,0],\"snap\":\"l\"}}}}}";
	hho::Book book;
	check(book.Add(text) == 1 && book.hasFree, "the file is read: one gun and the empty hand");
	check(book.Add("{\"guns\":") == -1, "a broken file is refused");
	const hho::Gun* g = book.Find("gLOCK");
	check(g != nullptr && g->keep && g->r.ok && g->l.ok, "the weapon is found whatever the letters' size, and stays in the hand");
	check(book.Find("Fists") == nullptr, "a weapon without holds has none");
	check(std::fabs(g->r.bends.a[0][0][1] - 10.1) < 1e-9 && std::fabs(g->r.bends.a[4][2][2] - 14.4) < 1e-9, "45 bends: finger, joint, then curl spread twist");

	hho::Want w = hho::wanted(*g, false, "GLKEA");
	check(w.ok && apart(w.at.p, vec(0, -0.1, 0.05)) < 1e-9, "a picture without its own entry: the gun's hold");
	w = hho::wanted(*g, false, "GLKEB");
	check(apart(w.at.p, vec(0, -0.09, 0.06)) < 1e-9 && std::fabs(turned(w.at.q, g->r.at.q) - 2) < 1e-6, "the recoil picture moves the right hand");
	check(apart(hho::wanted(*g, true, "GLKEB").at.p, g->l.at.p) < 1e-9, "...and leaves the left one where it is said nothing about");
	w = hho::wanted(*g, true, "glkef");
	check(w.snap && apart(w.at.p, vec(0, -0.3, 0)) < 1e-9 && std::fabs(w.bends.a[0][0][0] - 30) < 1e-9, "a reload picture: place, fingers and the jump");
	w = hho::wanted(*g, false, "GLKEG");
	check(!w.snap && apart(w.at.p, vec(0, -0.2, 0)) < 1e-9 && std::fabs(w.bends.a[0][0][0] - 30) < 1e-9, "the right hand has fingers of its own and glides");
	w = hho::wanted(*g, true, "GLKEG");
	check(w.snap && std::fabs(w.bends.a[0][0][0] - 20) < 1e-9, "...while the left one jumps in the same picture, with its own fingers");

	// turns: Rz Ry Rx, the same as the fitting tool
	const brg::Basis b = bbn::to_basis(hho::turn_of(0, 90, 0));
	check(apart(b.z, vec(1, 0, 0)) < 1e-9 && apart(b.x, vec(0, 0, -1)) < 1e-9, "a quarter turn about y takes back to right");

	// the mirror
	hho::Place p; p.p = vec(0.03, -0.1, 0.04); p.q = hho::turn_of(12, -25, 40);
	const hho::Place m = hho::mirrored(p);
	const brg::Basis pb = bbn::to_basis(p.q), mb = bbn::to_basis(m.q);
	check(apart(mb.z, vec(-pb.z.x, pb.z.y, pb.z.z)) < 1e-9 && apart(mb.y, vec(-pb.y.x, pb.y.y, pb.y.z)) < 1e-9, "mirrored: the fingers and the thumb's side are the mirror's");
	check(apart(mb.x, vec(pb.x.x, -pb.x.y, -pb.x.z)) < 1e-9, "...and the frame stays a right-handed one (the palm is on the other side)");
	const hho::Place mm = hho::mirrored(m);
	check(apart(mm.p, p.p) < 1e-9 && turned(mm.q, p.q) < 1e-6, "twice mirrored is the same again");

	// moving
	hho::Mover mv;
	hho::Want a = hho::wanted(*g, true, "GLKEA"), c = hho::wanted(*g, true, "GLKEF");
	mv.Go(a, true, 0.1, 0.011);
	check(apart(mv.now.p, a.at.p) < 1e-9, "the first time on a gun: straight there");
	c.snap = false;
	mv.Go(c, true, 0.2, 0.1);
	const double half = apart(mv.now.p, a.at.p) / apart(c.at.p, a.at.p);
	check(half > 0.49 && half < 0.51, "a glide is half way after half its time");
	mv.Go(c, false, 0.2, 0.1);
	check(apart(mv.now.p, c.at.p) < 1e-9, "...and there at the end");
	mv.Go(a, true, 0.2, 0.05);
	mv.Go(c, true, 0.2, 0.0);
	const brg::Vec before = mv.now.p;
	mv.Go(c, false, 0.2, 0.001);
	check(apart(before, mv.now.p) < 0.002, "turned back half way: no jump");
	mv.Forget(); mv.Go(a, true, 0.2, 0.01);
	c.snap = true; mv.Go(c, true, 0.2, 0.01);
	check(apart(mv.now.p, c.at.p) < 1e-9 && mv.b.a[0][0][0] < 21, "with the part it carries the hand jumps, the fingers still close smoothly");

	// into the room
	brg::Basis room = bbn::rot_y(90);
	const hho::Place r = hho::in_frame(room, vec(1, 2, 3), p);
	check(apart(r.p, vec(1 + 0.04, 2 - 0.1, 3 - 0.03)) < 1e-9, "a place on the gun, in the room");
	check(apart(hho::tilted(brg::identity_basis(), -40).z, vec(0, std::sin(40 * brg::kPi / 180), std::cos(40 * brg::kPi / 180))) < 1e-9, "the tilt is the engine's (nose down)");

	for (int i = 1; i < argc; ++i)
	{
		std::ifstream f(argv[i], std::ios::binary);
		std::stringstream ss; ss << f.rdbuf();
		hho::Book real;
		const int guns = real.Add(ss.str());
		std::printf("%s: %d guns, the empty hand %s\n", argv[i], guns, real.hasFree ? "too" : "NOT");
		check(guns > 0 && real.hasFree, "the shipped file is read");
	}
	std::printf("%d of %d passed\n", n - fails, n);
	return fails ? 1 : 0;
}
