// body_bones_test.cpp -- numeric checks of body_bones.h against the stand-in body's skeleton (2026-12-17).
// Build and run: engine\run_body_bones_test.bat. Every check prints PASS or FAIL; the exit code is the
// number of failures. The checks walk the bones forward from the answers the way the engine does (each
// bone's place and turn relative to its parent), with code of their own, and compare with the rig's joints.
#include <cstdio>
#include "body_bones.h"
#include "body_bones_testdata.h"
#include <cstdlib>

using namespace brg;

static int failures = 0;
static void check(bool ok, const char* what)
{
	std::printf("%s  %s\n", ok ? "PASS" : "FAIL", what);
	if (!ok) ++failures;
}
static int find(const char* name)
{
	for (int i = 0; i < kTestJointCount; ++i) if (std::strcmp(kTestJointName[i], name) == 0) return i;
	return -1;
}
static double rnd(double a, double b) { return a + (b - a) * (std::rand() / (double)RAND_MAX); }

// model space -> tracking space for a body standing at the tracking origin, facing -z (yaw 0), floor at y = 0
static Vec m2t(Vec m) { return vec(-m.y, m.z, -m.x); }
static Vec t2m(Vec t) { return vec(-t.z, -t.x, t.y); }

// The engine's walk: every bone's matrix is its parent's times (place, turn); a bone the answer leaves alone
// keeps its rest place and turn.
static void walk(const bbn::Skeleton& s, const std::vector<bbn::BoneOut>& out, std::vector<Vec>& p, std::vector<Basis>& g)
{
	p.resize(s.count); g.resize(s.count);
	for (int i = 0; i < s.count; ++i)
	{
		const Vec t = out[i].set_t ? out[i].t : s.rest_t[i];
		const Basis r = out[i].set_q ? bbn::to_basis(out[i].q) : s.rest_r[i];
		if (s.parent[i] < 0) { p[i] = t; g[i] = r; }
		else { p[i] = p[s.parent[i]] + bbn::apply(g[s.parent[i]], t); g[i] = bbn::mul(g[s.parent[i]], r); }
	}
}
static double basis_diff(const Basis& a, const Basis& b) { return len(a.x - b.x) + len(a.y - b.y) + len(a.z - b.z); }

int main()
{
	bbn::Skeleton s;
	bbn::prepare(s, kTestJointCount, kTestJointParent, &kTestJointT[0][0], &kTestJointQ[0][0], find, 1.0);
	check(s.ok, "the stand-in body's skeleton has every bone the rig drives");
	if (!s.ok) { std::printf("missing: %s\n", s.why); return 1; }
	int fingers = 0;
	for (int side = 0; side < 2; ++side) for (int f = 0; f < 5; ++f) for (int j = 0; j < 3; ++j) if (s.finger[side][f][j] >= 0) ++fingers;
	check(fingers == 30, "all 30 finger bones found by Enhanced VR Presence's names");

	// quaternion round trip
	{
		double worst = 0;
		for (int i = 0; i < s.count; ++i) { double d = basis_diff(bbn::to_basis(bbn::to_quat(s.rest_r[i])), s.rest_r[i]); if (d > worst) worst = d; }
		check(worst < 1e-6, "turn -> quaternion -> turn comes back the same for every rest bone");
	}
	// the rest hands' controller frames
	{
		const Basis hl = s.rest_frame[bbn::HandL], hr = s.rest_frame[bbn::HandR];
		check(dot(cross(hl.x, hl.y), hl.z) > 0.999 && dot(cross(hr.x, hr.y), hr.z) > 0.999, "the rest hand frames are right-handed");
		check(hl.x.x > 0.5 && hr.x.x > 0.5, "rest hands: the left palm faces right and the right palm faces left (controller +x to the right for both)");
		check(hl.y.z < -0.9 && hr.y.z < -0.9, "rest hands: the thumbs' side is forward on both");
	}

	const Params p;
	const double floor_y = 0.0;

	// 1. THE REST POSE COMES BACK. Head and hands put exactly where the model's rest pose has them.
	{
		Input in;
		in.head = identity_basis();
		const Vec neck_t = m2t(s.rest_p[s.bone[bbn::Neck]]);
		in.head_pos = neck_t + vec(0, p.neck_below_head, 0) + forward_of(in.head) * p.head_centre_back;
		in.floor_y = floor_y; in.speed = 0; in.move_dir = vec(0, 0, -1);
		bbn::Extra ex;
		for (int side = 0; side < 2; ++side)
		{
			const Basis h = s.rest_frame[side == Right ? bbn::HandR : bbn::HandL];     // body space = tracking here
			const Vec wrist = m2t(s.rest_p[s.bone[side == Right ? bbn::HandR : bbn::HandL]]);
			in.hand[side].valid = true; in.hand[side].b = h;
			in.hand[side].pos = wrist - h.z * p.wrist_back_of_controller + h.y * p.wrist_below_controller;
			ex.hand[side] = h; ex.hand_valid[side] = true;
		}
		State st; Rig rig;
		update(in, p, 1.0 / 90, st, rig);
		std::vector<bbn::BoneOut> out;
		bbn::solve(s, rig, floor_y, ex, out);
		std::vector<Vec> wp; std::vector<Basis> wg;
		walk(s, out, wp, wg);
		double worst_p = 0, worst_g = 0; int worst_i = 0;
		for (int i = 0; i < s.count; ++i)
		{
			double dp = len(wp[i] - s.rest_p[i]), dg = basis_diff(wg[i], s.rest_g[i]);
			if (dp > worst_p) { worst_p = dp; worst_i = i; }
			if (dg > worst_g) worst_g = dg;
		}
		std::printf("      rest pose: worst place %.2e m (%s), worst turn %.2e\n", worst_p, kTestJointName[worst_i], worst_g);
		// a tenth of a millimetre: the rest arm is exactly at full reach, where the two-bone solve rounds a hair
		check(worst_p < 1e-4, "rest pose in -> every bone lands on its rest place (within 0.1 mm)");
		check(worst_g < 1e-3, "rest pose in -> every bone has its rest turn");
	}

	// 2. ANY POSE: the bones land on the rig's joints, each limb bone points at its next joint, the hands follow the controllers.
	{
		std::srand(20261217);
		double worst_joint = 0, worst_aim = 0, worst_hand = 0, worst_palm = 0;
		bool left_is_left = true;
		for (int n = 0; n < 2000; ++n)
		{
			Input in;
			const double yaw = rnd(-180, 180), pitch = rnd(-50, 50);
			Basis hb = identity_basis();
			{
				const double a = yaw * kPi / 180, c = std::cos(a), sn = std::sin(a);
				const double b = pitch * kPi / 180, cb = std::cos(b), sb = std::sin(b);
				Vec f = vec(-sn * cb, sb, -c * cb);                 // forward
				hb.z = f * -1.0; hb.x = unit(cross(vec(0, 1, 0), hb.z)); hb.y = cross(hb.z, hb.x);
			}
			in.head = hb;
			in.head_pos = vec(rnd(-0.5, 0.5), rnd(0.9, 1.8), rnd(-0.5, 0.5));
			in.floor_y = floor_y; in.speed = rnd(0, 3); in.move_dir = unit(vec(rnd(-1, 1), 0, rnd(-1, 1)));
			bbn::Extra ex;
			for (int side = 0; side < 2; ++side)
			{
				Basis c = identity_basis();
				Vec f = unit(vec(rnd(-1, 1), rnd(-1, 1), rnd(-1, 1)));
				c.z = f * -1.0; c.x = unit(cross(vec(0.1, 1, 0.2), c.z)); c.y = cross(c.z, c.x);
				in.hand[side].valid = true; in.hand[side].b = c;
				in.hand[side].pos = in.head_pos + vec(rnd(-0.6, 0.6), rnd(-0.8, 0.2), rnd(-0.7, 0.1));
				ex.hand[side] = c; ex.hand_valid[side] = true;
			}
			State st; Rig rig;
			for (int k = 0; k < 5; ++k) update(in, p, 1.0 / 90, st, rig);
			std::vector<bbn::BoneOut> out;
			bbn::solve(s, rig, floor_y, ex, out);
			std::vector<Vec> wp; std::vector<Basis> wg;
			walk(s, out, wp, wg);
			const bbn::BodyFrame bf = bbn::body_frame(rig, floor_y);
			auto M = [&](Vec t) { return bbn::b2m(bbn::pos_b(bf, t)); };
			auto joint = [&](int b, Vec t) { double d = len(wp[s.bone[b]] - M(t)); if (d > worst_joint) worst_joint = d; };
			joint(bbn::Hips, rig.hip_centre); joint(bbn::Neck, rig.neck);
			for (int side = 0; side < 2; ++side)
			{
				const bool r = side == Right;
				const int ua = r ? bbn::UpperArmR : bbn::UpperArmL, fa = r ? bbn::ForearmR : bbn::ForearmL, ha = r ? bbn::HandR : bbn::HandL;
				const int th = r ? bbn::ThighR : bbn::ThighL, sh = r ? bbn::ShinR : bbn::ShinL, ft = r ? bbn::FootR : bbn::FootL;
				joint(ua, rig.shoulder[side]); joint(fa, rig.elbow[side]); joint(ha, rig.wrist[side]);
				joint(th, rig.hip[side]); joint(sh, rig.knee[side]); joint(ft, rig.ankle[side]);
				// each limb bone still points at its next joint, the way it does at rest
				const int pairs[4][2] = { { ua, fa }, { fa, ha }, { th, sh }, { sh, ft } };
				for (auto& pr : pairs)
				{
					const int a = s.bone[pr[0]], b = s.bone[pr[1]];
					if (len(wp[b] - wp[a]) < 1e-4) continue;
					const Vec rest_dir_local = bbn::apply_t(s.rest_g[a], unit(s.rest_p[b] - s.rest_p[a]));
					const double d = len(bbn::apply(wg[a], rest_dir_local) - unit(wp[b] - wp[a]));
					if (d > worst_aim) worst_aim = d;
				}
				// the hand: its fingers along the controller's forward, its palm to the controller's +x (left) or -x (right)
				const int hi = s.bone[ha];
				const Vec fingers_rest = bbn::apply_t(s.rest_g[hi], unit(s.rest_p[s.finger[side][2][0]] - s.rest_p[hi]));
				const Vec fingers_now_b = bbn::m2b(bbn::apply(wg[hi], fingers_rest));
				const Vec ctrl_fwd_b = bbn::dir_b(bf, in.hand[side].b.z * -1.0);
				double d = len(fingers_now_b - ctrl_fwd_b); if (d > worst_hand) worst_hand = d;
				Vec palm_rest_m = cross(unit(s.rest_p[s.finger[side][2][0]] - s.rest_p[hi]), s.rest_p[s.finger[side][1][0]] - s.rest_p[s.finger[side][4][0]]);
				palm_rest_m = unit(palm_rest_m) * (r ? -1.0 : 1.0);
				const Vec palm_now_b = bbn::m2b(bbn::apply(wg[hi], bbn::apply_t(s.rest_g[hi], palm_rest_m)));
				const Vec want = bbn::dir_b(bf, in.hand[side].b.x) * (r ? -1.0 : 1.0);
				d = len(palm_now_b - want); if (d > worst_palm) worst_palm = d;
			}
			// the left shoulder is on the body's left (model +Y), the right one on its right
			if (wp[s.bone[bbn::UpperArmL]].y <= 0 || wp[s.bone[bbn::UpperArmR]].y >= 0) left_is_left = false;
		}
		std::printf("      2000 poses: worst joint %.2e m, worst limb aim %.2e, worst hand %.2e, worst palm %.2e\n", worst_joint, worst_aim, worst_hand, worst_palm);
		check(worst_joint < 1e-6, "every driven bone lands on the rig's joint");
		check(worst_aim < 1e-5, "upper arms, forearms, thighs and shins point at their next joint");
		check(worst_hand < 1e-5, "the fingers run along the controller's forward");
		check(worst_palm < 1e-5, "the left palm faces the controller's right, the right palm its left");
		check(left_is_left, "the left shoulder is on the body's left in every pose");
	}

	// 2b. A PALM TURNED ALL THE WAY ROUND, the arm bent and straight: no joint is wrung, and nothing jumps.
	{
		double worst_elbow = 0, worst_wrist = 0, worst_step = 0;
		for (int side = 0; side < 2; ++side) for (int straight = 0; straight < 2; ++straight)
		{
			const bool r = side == Right;
			const int ua = r ? bbn::UpperArmR : bbn::UpperArmL, fa = r ? bbn::ForearmR : bbn::ForearmL, ha = r ? bbn::HandR : bbn::HandL;
			Basis was[3]; bool have = false;
			for (int deg = 0; deg <= 720; ++deg)
			{
				const double a = (deg * 0.5) * (r ? 1 : -1);		// from palms facing each other: a right palm turns up with +
				Input in;
				in.head_pos = vec(0, 1.62, 0); in.head = identity_basis(); in.floor_y = 0; in.speed = 0; in.move_dir = vec(0, 0, -1);
				for (int k = 0; k < 2; ++k) in.hand[k].valid = false;
				in.hand[side].valid = true; in.hand[side].b = bbn::rolled(identity_basis(), a);
				in.hand[side].pos = vec(r ? 0.2 : -0.2, 1.3, straight ? -0.9 : -0.35);
				bbn::Extra ex; ex.hand[side] = in.hand[side].b; ex.hand_valid[side] = true;
				State st; Rig rig; update(in, p, 1.0 / 90, st, rig);
				std::vector<bbn::BoneOut> out; bbn::solve(s, rig, 0, ex, out);
				std::vector<Vec> wp; std::vector<Basis> wg; walk(s, out, wp, wg);
				Basis now[3]; const int b[3] = { ua, fa, ha };
				for (int k = 0; k < 3; ++k) { const Basis m = bbn::mul(wg[s.bone[b[k]]], bbn::transpose(s.rest_g[s.bone[b[k]]])); now[k] = m; }
				auto length = [&](int k) { Vec d = k == 0 ? wp[s.bone[fa]] - wp[s.bone[ua]] : wp[s.bone[ha]] - wp[s.bone[fa]]; return unit(d); };
				auto twist = [&](int k)		// joint k (1 = elbow, 2 = wrist): the turn about the forearm that is left between its two bones
				{
					const Vec ax = length(1);
					const Basis q = bbn::mul(now[k], bbn::transpose(now[k - 1]));
					Vec z = bbn::apply(bbn::transpose(q), ax);
					Vec y = unit(cross(z, std::fabs(z.x) < 0.9 ? vec(1, 0, 0) : vec(0, 1, 0)));		// carried over by the swing alone, against carried by the turn
					Vec sw = cross(z, ax); const double sl = len(sw);
					const Vec y0 = sl > 1e-9 ? bbn::turn_about(y, sw * (1 / sl), std::atan2(sl, dot(z, ax))) : y;
					const Vec y1 = bbn::apply(q, y);
					return std::fabs(std::atan2(dot(cross(y0, y1), ax), dot(y0, y1))) * 180 / kPi;
				};
				if (std::fabs(wrap_deg(a)) <= 90)		// palm down over thumb up to palm up: all an arm can do
				{
					worst_elbow = std::fmax(worst_elbow, twist(1)); worst_wrist = std::fmax(worst_wrist, twist(2));
				}
				if (have) for (int k = 0; k < 3; ++k) worst_step = std::fmax(worst_step, basis_diff(now[k], was[k]) * 180 / kPi);
				for (int k = 0; k < 3; ++k) was[k] = now[k];
				have = true;
			}
		}
		char line[160];
		std::snprintf(line, sizeof(line), "a palm turned from down to up wrings neither elbow (%.0f degrees) nor wrist (%.0f): under 90", worst_elbow, worst_wrist);
		check(worst_elbow < 90 && worst_wrist < 90 && worst_elbow > 60, line);
		std::snprintf(line, sizeof(line), "a hand turned all the way round by half a degree at a time never makes the arm jump (most %.1f degrees)", worst_step);
		check(worst_step < 5, line);
	}

	// 3. FINGERS: a curl closes the finger towards the palm.
	{
		Input in; in.head = identity_basis(); in.head_pos = vec(0, 1.65, -0.08); in.floor_y = 0; in.speed = 0; in.move_dir = vec(0, 0, -1);
		in.hand[Left].valid = in.hand[Right].valid = false;
		State st; Rig rig; update(in, p, 1.0 / 90, st, rig);
		bbn::Extra ex0, ex1;
		for (int side = 0; side < 2; ++side) for (int f = 0; f < 5; ++f) for (int j = 0; j < 3; ++j) ex1.curl[side][f][j] = 60;
		std::vector<bbn::BoneOut> o0, o1; std::vector<Vec> p0, p1; std::vector<Basis> g0, g1;
		bbn::solve(s, rig, 0, ex0, o0); walk(s, o0, p0, g0);
		bbn::solve(s, rig, 0, ex1, o1); walk(s, o1, p1, g1);
		bool closes = true;
		for (int side = 0; side < 2; ++side)
		{
			const int hi = s.bone[side == Right ? bbn::HandR : bbn::HandL];
			Vec palm = cross(unit(p0[s.finger[side][2][0]] - p0[hi]), p0[s.finger[side][1][0]] - p0[s.finger[side][4][0]]);
			palm = unit(palm) * (side == Right ? -1.0 : 1.0);
			for (int f = 1; f < 5; ++f)
			{
				const int tip = s.finger[side][f][2];
				if (dot(p1[tip] - p0[tip], palm) <= 0.005) closes = false;      // the last joint moved towards the palm side
			}
		}
		check(closes, "a 60 degree curl moves every fingertip towards the palm, on both hands");
		check(len(p1[s.bone[bbn::HandL]] - p0[s.bone[bbn::HandL]]) < 1e-9, "curling the fingers does not move the hand");
	}

	std::printf("\n%d failure(s)\n", failures);
	return failures;
}
