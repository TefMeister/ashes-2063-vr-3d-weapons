// hand_holds.h -- where the player's hands sit on the weapon, and how their fingers bend (2026-12-24, ASH-069).
//
// The guns were tuned in the headset to the player's real palm, which sits about 10 cm below the controller's own zero
// point; so a hand drawn AT the controller floats beside the gun. Here the hand belongs to the GUN: a file says for every
// weapon where each wrist sits, how the hand is turned and how every finger bends, in the gun's own frame.
//
// THE GUN'S FRAME: the weapon hand's controller tilted by openvr_weaponRotate: x right, y up, z back, metres.
// THE HAND'S FRAME (body_bones.h, rest_hand_frame): the wrist at 0, -z along the fingers, +y the thumb's side,
//   +x where the LEFT palm faces (the right palm faces -x).
// A FINGER JOINT: three angles in degrees over its rest turn: curl (about its own x, + = closing), spread (z), twist (y).
//
// THE FILE (lump HANDHOLD.json; every one found is read, a later one wins):
//   { "free":    { "pos": [x,y,z], "rot": [x,y,z], "open": [45], "shut": [45] },        a RIGHT hand holding nothing, in its own
//                                                                                       controller's frame, tilted like a gun
//     "classes": { "<weapon class>": "<gun>" },
//     "guns":    { "<gun>": { "keep": 1,                                                 stays in the hand on frames without a picture
//                             "r": { "pos", "rot", "bends": [45] }, "l": { ... },
//                             "bends":  { "<name>": [45] },
//                             "reload": { "pics": ["GLKED", ..], "tics": [1, ..], "alias": { "GLOK": "GLKE" }, "done": "GLOKT" },   its order
//                             "frames": { "GLKEB": { "r": [6], "l": [6], "lb": "<name>", "snap": 1 } } } } }
//   rot: degrees, turned about x first, then y, then z. 45 = thumb, index .. little finger, three joints each, curl spread twist.
//   A frame's "r" / "l" (place, turn) take the place of the gun's own while that picture of the weapon shows: the recoil, and
//   a hand's way through a reload. "lb" / "rb": the fingers for it, by name. "snap": the hand jumps with the part it carries
//   instead of gliding there (1 = both hands, "l" or "r" = that one).
//
// Pure C++17, no engine types; tested on its own by engine/run_hand_holds_test.bat in the Ashes repo.
#pragma once
#include "body_bones.h"
#include "evp_zones.h"
#include <map>
#include <string>
#include <cctype>
#include <utility>
#include <vector>

namespace hho {

using brg::Vec;
using brg::Basis;
using brg::vec;
using bbn::Quat;

const double kGlideSec = 0.12;		// a hand's way from one place on the gun to the next, unless the weapon's picture lasts longer
const double kGlideMostSec = 0.30;
const double kLetGoSec = 0.16;		// from the gun to the player's own hand, and back

struct Bends { double a[5][3][3] = {}; };		// [finger, 0 = thumb][joint][curl, spread, twist]
struct Place { Vec p = { 0, 0, 0 }; Quat q = { 0, 0, 0, 1 }; };
struct Hold { bool ok = false; Place at; Bends bends; };

inline Quat turn_of(double rx, double ry, double rz)		// Rz * Ry * Rx, degrees
{
	return bbn::to_quat(bbn::mul(bbn::rot_z(rz), bbn::mul(bbn::rot_y(ry), bbn::rot_x(rx))));
}

inline Quat blend(const Quat& a, Quat b, double t)
{
	double d = a.x * b.x + a.y * b.y + a.z * b.z + a.w * b.w;
	if (d < 0) { b.x = -b.x; b.y = -b.y; b.z = -b.z; b.w = -b.w; d = -d; }
	double ka = 1 - t, kb = t;
	if (d < 0.9995) { const double w = std::acos(d), s = std::sin(w); ka = std::sin((1 - t) * w) / s; kb = std::sin(t * w) / s; }
	Quat q = { a.x * ka + b.x * kb, a.y * ka + b.y * kb, a.z * ka + b.z * kb, a.w * ka + b.w * kb };
	const double n = std::sqrt(q.x * q.x + q.y * q.y + q.z * q.z + q.w * q.w);
	if (n > 1e-12) { q.x /= n; q.y /= n; q.z /= n; q.w /= n; }
	return q;
}
inline Place blend(const Place& a, const Place& b, double t) { Place r; r.p = a.p + (b.p - a.p) * t; r.q = blend(a.q, b.q, t); return r; }
inline Bends blend(const Bends& a, const Bends& b, double t)
{
	Bends r;
	for (int f = 0; f < 5; ++f) for (int j = 0; j < 3; ++j) for (int k = 0; k < 3; ++k) r.a[f][j][k] = a.a[f][j][k] + (b.a[f][j][k] - a.a[f][j][k]) * t;
	return r;
}
inline double ease(double t) { t = t < 0 ? 0 : t > 1 ? 1 : t; return t * t * (3 - 2 * t); }

// The same thing in a mirror (left <-> right): a right hand's hold for the left hand, or a whole gun for a left-handed player.
inline Place mirrored(const Place& s)
{
	Place r;
	r.p = vec(-s.p.x, s.p.y, s.p.z);
	r.q = { s.q.x, -s.q.y, -s.q.z, s.q.w };		// the hand's own +x is the left palm's side on both hands, so the mirror keeps the frame right-handed
	return r;
}
inline Bends mirrored(Bends b)
{
	for (int f = 0; f < 5; ++f) for (int j = 0; j < 3; ++j) { b.a[f][j][1] = -b.a[f][j][1]; b.a[f][j][2] = -b.a[f][j][2]; }
	return b;
}
inline Hold mirrored(Hold h) { h.at = mirrored(h.at); h.bends = mirrored(h.bends); return h; }

struct Key { bool hasR = false, hasL = false, snapR = false, snapL = false; Place r, l; std::string rb, lb; };

// The pictures of a weapon's reload in the order and for as long as they play: a point of the reload 0..60 is a picture and back.
struct Reload
{
	std::vector<std::pair<std::string, double>> pics;		// picture, where it begins (0..60)
	std::map<std::string, std::string> alias;				// the same moment in other pictures: a whole set ("GLOK" as "GLKE") or one ("FFARF" as "FFARK")
	std::string done;										// the picture with which the hands' work is over: pictures that come again after it move no hand
	bool Ok() const { return !pics.empty(); }
	// The picture whose hold counts at this point: the one that shows, or `done` once that has played.
	std::string Holds(const std::string& pic, double step) const
	{
		if (!done.empty()) for (const auto& k : pics) if (k.first == done) return step >= k.second - 1e-9 && step > 0 ? done : pic;
		return pic;
	}
	std::string At(double step) const
	{
		size_t i = 0;
		while (i + 1 < pics.size() && pics[i + 1].second <= step + 1e-9) i++;
		return pics.empty() ? "" : pics[i].first;
	}
	// Where picture `pic` is; the first one at or after `last` when it comes more than once. -1 = not of the reload.
	double Of(const std::string& pic, double last) const
	{
		for (int turn = 0; turn < 2; ++turn)
		{
			std::string p = pic;
			if (turn)
			{
				auto a = alias.find(pic);
				if (a != alias.end()) p = a->second;
				else if ((a = alias.find(pic.substr(0, 4))) != alias.end()) p = a->second + pic.substr(4);
				else return -1;
			}
			double first = -1;
			for (const auto& k : pics) if (k.first == p) { if (k.second >= last - 1e-9) return k.second; if (first < 0) first = k.second; }
			if (first >= 0) return first;
		}
		return -1;
	}
};

struct Gun
{
	bool keep = false;
	Reload reload;
	Hold r, l;
	std::map<std::string, Bends> bends;
	std::map<std::string, Key> frames;
};

inline std::string lower(std::string s) { for (char& c : s) c = (char)std::tolower((unsigned char)c); return s; }
inline std::string upper(std::string s) { for (char& c : s) c = (char)std::toupper((unsigned char)c); return s; }

class Book
{
public:
	// One file's text added. Returns how many guns it held, -1 = not readable.
	int Add(const std::string& text)
	{
		auto n = evpz::Parse(text);
		if (!n) return -1;
		if (const evpz::Node* f = n->Kid("free"))
		{
			hasFree = ReadPlace(f, free) && ReadBends(f->Kid("open"), freeOpen) && ReadBends(f->Kid("shut"), freeShut);
		}
		if (const evpz::Node* c = n->Kid("classes"))
			for (const auto& k : c->kids) if (k.second->isStr) classes[lower(k.first)] = k.second->str;
		int count = 0;
		if (const evpz::Node* g = n->Kid("guns")) for (const auto& k : g->kids)
		{
			Gun gun;
			const evpz::Node* keep = k.second->Kid("keep");
			gun.keep = keep && keep->isNum && keep->num != 0;
			ReadHold(k.second->Kid("r"), gun.r);
			ReadHold(k.second->Kid("l"), gun.l);
			if (const evpz::Node* b = k.second->Kid("bends")) for (const auto& e : b->kids) { Bends v; if (ReadBends(e.second.get(), v)) gun.bends[e.first] = v; }
			if (const evpz::Node* b = k.second->Kid("frames")) for (const auto& e : b->kids)
			{
				Key key;
				key.hasR = ReadSix(e.second->Kid("r"), key.r);
				key.hasL = ReadSix(e.second->Kid("l"), key.l);
				const evpz::Node* lb = e.second->Kid("lb"); if (lb && lb->isStr) key.lb = lb->str;
				const evpz::Node* rb = e.second->Kid("rb"); if (rb && rb->isStr) key.rb = rb->str;
				if (const evpz::Node* sn = e.second->Kid("snap"))
				{
					key.snapR = (sn->isNum && sn->num != 0) || (sn->isStr && sn->str == "r");
					key.snapL = (sn->isNum && sn->num != 0) || (sn->isStr && sn->str == "l");
				}
				gun.frames[upper(e.first)] = key;
			}
			if (const evpz::Node* r = k.second->Kid("reload"))
			{
				const evpz::Node* pics = r->Kid("pics"); const evpz::Node* tics = r->Kid("tics");
				if (pics && tics && pics->isList && tics->isList && pics->list.size() == tics->list.size() && !pics->list.empty())
				{
					double all = 0, at = 0;
					for (const auto& t : tics->list) all += t->num;
					for (size_t i = 0; i < pics->list.size() && all > 0; ++i) { gun.reload.pics.push_back({ upper(pics->list[i]->str), 60.0 * at / all }); at += tics->list[i]->num; }
				}
				if (const evpz::Node* d = r->Kid("done")) gun.reload.done = upper(d->str);
				if (const evpz::Node* a = r->Kid("alias")) for (const auto& e : a->kids) gun.reload.alias[upper(e.first)] = upper(e.second->str);
			}
			guns[k.first] = gun;
			count++;
		}
		return count;
	}
	const Gun* Find(const std::string& cls) const
	{
		auto c = classes.find(lower(cls));
		if (c == classes.end()) return nullptr;
		auto g = guns.find(c->second);
		return g == guns.end() ? nullptr : &g->second;
	}
	bool hasFree = false;
	Place free;
	Bends freeOpen, freeShut;
	size_t Guns() const { return guns.size(); }

	static bool Numbers(const evpz::Node* n, size_t count, double* out)
	{
		if (n == nullptr || !n->isList || n->list.size() != count) return false;
		for (size_t i = 0; i < count; ++i) { if (!n->list[i]->isNum) return false; out[i] = n->list[i]->num; }
		return true;
	}
	static bool ReadSix(const evpz::Node* n, Place& out)
	{
		double v[6];
		if (!Numbers(n, 6, v)) return false;
		out.p = vec(v[0], v[1], v[2]); out.q = turn_of(v[3], v[4], v[5]);
		return true;
	}
	static bool ReadPlace(const evpz::Node* n, Place& out)
	{
		double p[3], r[3];
		if (n == nullptr || !Numbers(n->Kid("pos"), 3, p) || !Numbers(n->Kid("rot"), 3, r)) return false;
		out.p = vec(p[0], p[1], p[2]); out.q = turn_of(r[0], r[1], r[2]);
		return true;
	}
	static bool ReadBends(const evpz::Node* n, Bends& out)
	{
		double v[45];
		if (!Numbers(n, 45, v)) return false;
		for (int i = 0; i < 45; ++i) out.a[i / 9][(i / 3) % 3][i % 3] = v[i];
		return true;
	}
	static void ReadHold(const evpz::Node* n, Hold& out) { out.ok = n != nullptr && ReadPlace(n, out.at) && ReadBends(n->Kid("bends"), out.bends); }

private:
	std::map<std::string, std::string> classes;
	std::map<std::string, Gun> guns;
};

// What a hand on the gun should be while the weapon shows picture `frame` ("GLKEB"): the frame's own, or the gun's.
struct Want { bool ok = false, snap = false; Place at; Bends bends; };
inline Want wanted(const Gun& g, bool left, const std::string& frame)
{
	Want w;
	const Hold& h = left ? g.l : g.r;
	w.ok = h.ok; w.at = h.at; w.bends = h.bends;
	auto k = g.frames.find(upper(frame));
	if (!w.ok || k == g.frames.end()) return w;
	const Key& key = k->second;
	if (left ? key.hasL : key.hasR) w.at = left ? key.l : key.r;
	w.snap = left ? key.snapL : key.snapR;
	const std::string& name = left ? key.lb : key.rb;
	if (!name.empty()) { auto b = g.bends.find(name); if (b != g.bends.end()) w.bends = b->second; }
	return w;
}

// One hand on the gun, moving between those: glides over `sec` seconds, or jumps ("snap", or the first time on this gun).
class Mover
{
public:
	void Forget() { have = false; }
	void Go(const Want& w, bool anew, double sec, double dt)
	{
		if (!have) { now = from = to = w.at; b = bFrom = bTo = w.bends; have = true; at = len = 1; return; }
		if (anew)
		{
			from = now; bFrom = b; to = w.at; bTo = w.bends; at = 0;
			len = sec < kGlideSec ? kGlideSec : sec > kGlideMostSec ? kGlideMostSec : sec;
			if (w.snap) { from = to; len = kGlideSec; }				// the place jumps with the part, the fingers still close smoothly
		}
		at += dt;
		const double t = ease(at / len);
		now = blend(from, to, t);
		b = blend(bFrom, bTo, t);
	}
	Place now; Bends b;
private:
	bool have = false;
	Place from, to; Bends bFrom, bTo;
	double at = 1, len = 1;
};

// A place in a frame (the gun, the controller) into the room.
inline Place in_frame(const Basis& b, const Vec& origin, const Place& p)
{
	Place r;
	r.p = origin + bbn::apply(b, p.p);
	r.q = bbn::to_quat(bbn::mul(b, bbn::to_basis(p.q)));
	return r;
}
// The controller's frame tilted about its own x: the gun's frame when one hand holds it.
inline Basis tilted(const Basis& controller, double deg) { return bbn::mul(controller, bbn::rot_x(deg)); }

} // namespace hho
