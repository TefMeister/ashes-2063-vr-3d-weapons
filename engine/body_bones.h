// body_bones.h -- the body rig's joints written into the BONES of one skinned model (2026-12-17, ASH-053).
//
// body_rig.h works out where the player's joints are (neck, shoulders, elbows, wrists, hips, knees, ankles)
// from the head and the two controllers. This header turns that into a PLACE and a TURN for each bone of a
// model whose bones carry the names of body/STANDARDS.md, relative to the bone's parent, ready for the
// engine's bone table (mode 2: instead of the animation's). Pure: no engine types, tested on its own by
// body_bones_test.cpp against the stand-in body's skeleton (body_bones_testdata.h).
//
// SPACES
//   tracking space: what the headset reports, metres, x right, y up, z back (OpenVR).
//   body space:     the same axes turned to the body's facing, origin on the floor under the hips.
//   model space:    the model file's, +X forward, +Y left, +Z up, origin on the floor between the feet.
//                   model = (-body.z, -body.x, body.y) * units per metre.
//
// HOW A BONE GETS ITS TURN. The rig gives every part a frame (body_rig.h: limb_basis). The same rule applied
// to the model's REST skeleton gives the frame that part has at rest. The turn from the one to the other,
// laid over the bone's rest turn, is the bone's turn now -- whatever way the model's own bone axes point.
// So the skeleton's builder is free in its axes; only the names and the rest pose matter.
//
// HOW A BONE GETS ITS PLACE. Every driven bone is put exactly ON the rig's joint. A model built to the rig's
// proportions does not stretch at all; any other one stretches a little at its joints, which is also how
// the arms fit a taller or shorter player without sizing a bone.
#pragma once
#include "body_rig.h"
#include <vector>
#include <cstring>
#include <cstdio>

namespace bbn {

using brg::Vec;
using brg::Basis;
using brg::vec;

struct Quat { double x, y, z, w; };

enum Bone { Hips = 0, Spine, Chest, Neck,
	UpperArmL, ForearmL, HandL, UpperArmR, ForearmR, HandR,
	ThighL, ShinL, FootL, ThighR, ShinR, FootR, kBoneCount };

inline const char* bone_name(int b)
{
	static const char* names[kBoneCount] = { "Hips", "Spine", "Chest", "Neck",
		"L_UpperArm", "L_Forearm", "L_Hand", "R_UpperArm", "R_Forearm", "R_Hand",
		"L_Thigh", "L_Shin", "L_Foot", "R_Thigh", "R_Shin", "R_Foot" };
	return names[b];
}
// fingers: [side][finger][joint], finger 0 = thumb, 1 = index .. 4 = pinky (Enhanced VR Presence's names)
inline void finger_name(int side, int finger, int joint, char* out, size_t n)
{
	static const char* f[5] = { "Thumb", "IndexF", "MiddleF", "RingF", "PinkyF" };
	snprintf(out, n, "%s_%s%d", side == brg::Right ? "R" : "L", f[finger], joint + 1);
}

// ---- small matrix helpers on brg::Basis (three columns)
inline Vec apply(const Basis& m, Vec v) { return m.x * v.x + m.y * v.y + m.z * v.z; }
inline Vec apply_t(const Basis& m, Vec v) { return vec(brg::dot(m.x, v), brg::dot(m.y, v), brg::dot(m.z, v)); }
inline Basis mul(const Basis& a, const Basis& b) { Basis r; r.x = apply(a, b.x); r.y = apply(a, b.y); r.z = apply(a, b.z); return r; }
inline Basis mul_t(const Basis& a, const Basis& b) { Basis r; r.x = apply_t(a, b.x); r.y = apply_t(a, b.y); r.z = apply_t(a, b.z); return r; }   // a^T * b
inline Basis transpose(const Basis& a)
{
	Basis r; r.x = vec(a.x.x, a.y.x, a.z.x); r.y = vec(a.x.y, a.y.y, a.z.y); r.z = vec(a.x.z, a.y.z, a.z.z); return r;
}
inline Vec b2m(Vec b) { return vec(-b.z, -b.x, b.y); }      // body space -> model space (a direction, or metres)
inline Vec m2b(Vec m) { return vec(-m.y, m.z, -m.x); }

inline Basis to_basis(const Quat& q)
{
	const double x = q.x, y = q.y, z = q.z, w = q.w;
	Basis m;
	m.x = vec(1 - 2 * (y * y + z * z), 2 * (x * y + z * w), 2 * (x * z - y * w));
	m.y = vec(2 * (x * y - z * w), 1 - 2 * (x * x + z * z), 2 * (y * z + x * w));
	m.z = vec(2 * (x * z + y * w), 2 * (y * z - x * w), 1 - 2 * (x * x + y * y));
	return m;
}
inline Quat to_quat(const Basis& m)
{
	// r[row][col]: column c of the basis is m.x / m.y / m.z
	const double r00 = m.x.x, r01 = m.y.x, r02 = m.z.x, r10 = m.x.y, r11 = m.y.y, r12 = m.z.y, r20 = m.x.z, r21 = m.y.z, r22 = m.z.z;
	Quat q;
	const double tr = r00 + r11 + r22;
	if (tr > 0) { double s = std::sqrt(tr + 1.0) * 2; q.w = 0.25 * s; q.x = (r21 - r12) / s; q.y = (r02 - r20) / s; q.z = (r10 - r01) / s; }
	else if (r00 > r11 && r00 > r22) { double s = std::sqrt(1.0 + r00 - r11 - r22) * 2; q.w = (r21 - r12) / s; q.x = 0.25 * s; q.y = (r01 + r10) / s; q.z = (r02 + r20) / s; }
	else if (r11 > r22) { double s = std::sqrt(1.0 + r11 - r00 - r22) * 2; q.w = (r02 - r20) / s; q.x = (r01 + r10) / s; q.y = 0.25 * s; q.z = (r12 + r21) / s; }
	else { double s = std::sqrt(1.0 + r22 - r00 - r11) * 2; q.w = (r10 - r01) / s; q.x = (r02 + r20) / s; q.y = (r12 + r21) / s; q.z = 0.25 * s; }
	const double n = std::sqrt(q.x * q.x + q.y * q.y + q.z * q.z + q.w * q.w);
	if (n > 1e-12) { q.x /= n; q.y /= n; q.z /= n; q.w /= n; }
	return q;
}
inline Basis orthonormal(Basis m)
{
	m.x = brg::unit(m.x);
	m.y = brg::unit(m.y - m.x * brg::dot(m.y, m.x));
	m.z = brg::cross(m.x, m.y);
	return m;
}
inline Basis rot_x(double deg)      // a turn about the frame's own x
{
	const double a = deg * brg::kPi / 180.0, c = std::cos(a), s = std::sin(a);
	Basis m; m.x = vec(1, 0, 0); m.y = vec(0, c, s); m.z = vec(0, -s, c); return m;
}
inline Basis rot_y(double deg)
{
	const double a = deg * brg::kPi / 180.0, c = std::cos(a), s = std::sin(a);
	Basis m; m.x = vec(c, 0, -s); m.y = vec(0, 1, 0); m.z = vec(s, 0, c); return m;
}
inline Basis rot_z(double deg)
{
	const double a = deg * brg::kPi / 180.0, c = std::cos(a), s = std::sin(a);
	Basis m; m.x = vec(c, s, 0); m.y = vec(-s, c, 0); m.z = vec(0, 0, 1); return m;
}

// ---- the model's skeleton, prepared once per model
struct Skeleton
{
	bool ok = false;
	int count = 0;
	std::vector<int> parent;
	std::vector<Vec> rest_t;            // local to the parent, model units
	std::vector<Basis> rest_r;          // local to the parent
	std::vector<Vec> rest_p;            // in model space
	std::vector<Basis> rest_g;          // in model space
	int bone[kBoneCount];               // joint index, -1 = the model has no such bone
	int finger[2][5][3];
	Basis rest_frame[kBoneCount];       // the RIG's frame of that part in the rest pose, in body space
	double units = 1.0;                 // model units per metre
	const char* why = "";               // when not ok
};

// The frame a controller would have if the model's REST hand held it: -z along the fingers, +x where the
// LEFT palm faces (the right palm faces -x), +y the thumb's side. Worked out from the knuckles.
inline Basis rest_hand_frame(const Skeleton& s, int side)
{
	const int hand = s.bone[side == brg::Right ? HandR : HandL];
	Vec fingers = s.rest_g[hand].y;                                 // fallback: the hand bone runs along its own Y
	const int mid = s.finger[side][2][0], idx = s.finger[side][1][0], pinky = s.finger[side][4][0];
	if (mid >= 0) fingers = s.rest_p[mid] - s.rest_p[hand];
	fingers = brg::unit(fingers);
	Vec palm = s.rest_g[hand].z;                                    // fallback: the stand-in's hand has its palm along +z
	if (idx >= 0 && pinky >= 0)
	{
		palm = brg::cross(fingers, s.rest_p[idx] - s.rest_p[pinky]);
		if (side == brg::Right) palm = palm * -1.0;
	}
	Basis h;
	h.z = m2b(fingers) * -1.0;
	h.x = m2b(palm) * (side == brg::Right ? -1.0 : 1.0);
	h.x = brg::unit(h.x - h.z * brg::dot(h.x, h.z));
	h.y = brg::cross(h.z, h.x);
	return h;
}

// names: a function giving the joint index of a bone name, or -1.
template <class FindJoint>
inline void prepare(Skeleton& s, int count, const int* parent, const double* t, const double* q, FindJoint find, double units_per_metre)   // t: 3 numbers a joint, q: 4 (x, y, z, w)
{
	s.ok = false; s.count = count; s.units = units_per_metre;
	s.parent.assign(parent, parent + count);
	s.rest_t.resize(count); s.rest_r.resize(count); s.rest_p.resize(count); s.rest_g.resize(count);
	for (int i = 0; i < count; ++i)
	{
		if (parent[i] >= i) { s.why = "a bone comes before its parent"; return; }
		s.rest_t[i] = vec(t[i * 3], t[i * 3 + 1], t[i * 3 + 2]);
		Quat qq; qq.x = q[i * 4]; qq.y = q[i * 4 + 1]; qq.z = q[i * 4 + 2]; qq.w = q[i * 4 + 3];
		s.rest_r[i] = to_basis(qq);
		if (parent[i] < 0) { s.rest_p[i] = s.rest_t[i]; s.rest_g[i] = s.rest_r[i]; }
		else { s.rest_p[i] = s.rest_p[parent[i]] + apply(s.rest_g[parent[i]], s.rest_t[i]); s.rest_g[i] = mul(s.rest_g[parent[i]], s.rest_r[i]); }
	}
	for (int b = 0; b < kBoneCount; ++b) s.bone[b] = find(bone_name(b));
	for (int side = 0; side < 2; ++side) for (int f = 0; f < 5; ++f) for (int j = 0; j < 3; ++j)
	{
		char name[32]; finger_name(side, f, j, name, sizeof(name));
		s.finger[side][f][j] = find(name);
	}
	static const int needed[] = { Hips, UpperArmL, ForearmL, HandL, UpperArmR, ForearmR, HandR, ThighL, ShinL, FootL, ThighR, ShinR, FootR };
	for (int b : needed) if (s.bone[b] < 0) { s.why = bone_name(b); return; }

	// The rig's frames for the rest pose, by the rig's own rule (body_rig.h step 5 and 6), in body space.
	const Vec up = vec(0, 1, 0), fwd = vec(0, 0, -1), right = vec(1, 0, 0);
	auto P = [&s](int b) { return m2b(s.rest_p[s.bone[b]]); };
	for (int side = 0; side < 2; ++side)
	{
		const bool r = side == brg::Right;
		const int ua = r ? UpperArmR : UpperArmL, fa = r ? ForearmR : ForearmL, ha = r ? HandR : HandL;
		const int th = r ? ThighR : ThighL, sh = r ? ShinR : ShinL, ft = r ? FootR : FootL;
		s.rest_frame[ha] = rest_hand_frame(s, side);
		s.rest_frame[ua] = brg::limb_basis(P(ua), P(fa), up, fwd * -1.0);
		s.rest_frame[fa] = brg::limb_basis(P(fa), P(ha), s.rest_frame[ha].y, up);
		s.rest_frame[th] = brg::limb_basis(P(th), P(sh), fwd, right);
		s.rest_frame[sh] = brg::limb_basis(P(sh), P(ft), fwd, right);
	}
	s.ok = true;
}

// ---- one frame's answer
struct BoneOut { bool set_t = false, set_q = false; Vec t; Quat q; };

struct Extra
{
	double head_yaw_rel = 0.0;          // the head's facing minus the body's, degrees, + = left: the neck half-follows
	Basis hand[2];                      // each controller's frame in TRACKING space (used when the rig's hand is valid)
	bool hand_valid[2] = { false, false };
	double hand_pitch = 0.0;            // the hand tipped about the controller's own x, degrees: how the glove sits on the controller
	double curl[2][5][3] = {};          // finger joint curls, degrees, + = closing
	double spread[2][5][3] = {};        // the same joints sideways (about their own z)...
	double twist[2][5][3] = {};         // ...and round their own length (y)
};

// rig -> body space
struct BodyFrame { Vec origin, right, up, back; };
inline BodyFrame body_frame(const brg::Rig& rig, double floor_y)
{
	BodyFrame f;
	f.origin = vec(rig.hip_centre.x, floor_y, rig.hip_centre.z);
	f.right = rig.body_right; f.up = vec(0, 1, 0); f.back = rig.body_forward * -1.0;
	return f;
}
inline Vec dir_b(const BodyFrame& f, Vec v) { return vec(brg::dot(v, f.right), brg::dot(v, f.up), brg::dot(v, f.back)); }
inline Vec pos_b(const BodyFrame& f, Vec p) { return dir_b(f, p - f.origin); }
inline Basis basis_b(const BodyFrame& f, const Basis& b) { Basis r; r.x = dir_b(f, b.x); r.y = dir_b(f, b.y); r.z = dir_b(f, b.z); return r; }

// The turn that takes the rest frame to the frame now (both in body space), laid over a rest turn in model space.
inline Basis turned(const Basis& now_b, const Basis& rest_b, const Basis& rest_g)
{
	const Basis d = mul(now_b, transpose(rest_b));
	Basis g;
	g.x = b2m(apply(d, m2b(rest_g.x))); g.y = b2m(apply(d, m2b(rest_g.y))); g.z = b2m(apply(d, m2b(rest_g.z)));
	return g;
}

// A palm turned up or down is a turn of the whole arm about its length. All of it at one joint wrings the sleeve out like a
// cloth (seen at the elbow 2026-12-24: 150 to 160 degrees on every long gun), so shoulder, elbow and wrist share it.
constexpr double kTwistShoulder = 0.2, kTwistElbow = 0.4;	// the wrist gets the rest
constexpr double kTwistMiddle = 90;		// degrees from the rest pose (palms down) to the middle of what an arm can do, thumb up
constexpr double kTwistFull = 115;		// shared in full this far to either side of the middle, less and less up to the far side, where left and right meet

inline Vec turn_about(Vec v, Vec axis, double rad)
{
	return v * std::cos(rad) + brg::cross(axis, v) * std::sin(rad) + axis * (brg::dot(axis, v) * (1 - std::cos(rad)));
}
inline Basis rolled(const Basis& b, double deg)		// about its own length (z)
{
	const double a = deg * brg::kPi / 180;
	Basis r; r.z = b.z; r.x = turn_about(b.x, b.z, a); r.y = turn_about(b.y, b.z, a);
	return r;
}
// How far limb `to` is turned about its own length against what limb `from` alone would do to it, degrees about its z.
inline double twist_between(const Basis& from, const Basis& from_rest, const Basis& to, const Basis& to_rest)
{
	const Basis d = mul(from, transpose(from_rest));
	Vec y = apply(d, to_rest.y);
	const Vec z = apply(d, to_rest.z);
	const Vec ax = brg::cross(z, to.z);
	const double s = brg::len(ax);
	if (s > 1e-9) y = turn_about(y, ax * (1 / s), std::atan2(s, brg::dot(z, to.z)));
	return std::atan2(brg::dot(brg::cross(y, to.y), to.z), brg::dot(y, to.y)) * 180 / brg::kPi;
}
// The part of a twist that shoulder and elbow take together times 1 (they get their shares of it), degrees; 0 at the far side.
inline double shared_twist(double t, bool right)
{
	const double mid = right ? -kTwistMiddle : kTwistMiddle;		// about z, which points BACK along the limb
	double off = brg::wrap_deg(t - mid);
	const double over = (std::fabs(off) - kTwistFull) / (180 - kTwistFull);
	const double w = over <= 0 ? 1 : 1 - over * over * (3 - 2 * over);
	return (mid + off) * w;
}

inline void solve(const Skeleton& s, const brg::Rig& rig, double floor_y, const Extra& ex, std::vector<BoneOut>& out,
	std::vector<Vec>* posed_p = nullptr, std::vector<Basis>* posed_g = nullptr)
{
	out.assign(s.count, BoneOut());
	if (!s.ok) return;
	const BodyFrame f = body_frame(rig, floor_y);
	std::vector<char> has(s.count, 0);
	std::vector<Vec> tp(s.count);
	std::vector<Basis> tg(s.count);
	auto target = [&](int b, Vec p_model, const Basis& g) { const int i = s.bone[b]; if (i >= 0) { has[i] = 1; tp[i] = p_model; tg[i] = g; } };
	auto M = [&](Vec tracking) { return b2m(pos_b(f, tracking)) * s.units; };

	// the trunk: upright, the hips where the rig has them, the neck where the rig has it, the rest spread between
	const int hips = s.bone[Hips];
	const Vec hips_m = M(rig.hip_centre);
	target(Hips, hips_m, s.rest_g[hips]);
	double k = 1.0;
	const Vec neck_m = M(rig.neck);
	if (s.bone[Neck] >= 0)
	{
		const double rest_span = s.rest_p[s.bone[Neck]].z - s.rest_p[hips].z;
		if (rest_span > 1e-6) k = (neck_m.z - hips_m.z) / rest_span;
	}
	for (int b : { Spine, Chest, Neck })
	{
		const int i = s.bone[b];
		if (i < 0) continue;
		Vec p = vec(s.rest_p[i].x, s.rest_p[i].y, hips_m.z + (s.rest_p[i].z - s.rest_p[hips].z) * k);
		Basis g = s.rest_g[i];
		if (b == Neck)
		{
			double a = ex.head_yaw_rel * 0.5;
			if (a > 40) a = 40; if (a < -40) a = -40;
			g = mul(rot_z(a), g);
		}
		target(b, p, g);
	}

	for (int side = 0; side < 2; ++side)
	{
		const bool r = side == brg::Right;
		const int ua = r ? UpperArmR : UpperArmL, fa = r ? ForearmR : ForearmL, ha = r ? HandR : HandL;
		const int th = r ? ThighR : ThighL, sh = r ? ShinR : ShinL, ft = r ? FootR : FootL;
		Basis ua_b = basis_b(f, rig.parts[r ? brg::UpperArmR : brg::UpperArmL].b);
		Basis fa_b = basis_b(f, rig.parts[r ? brg::ForearmR : brg::ForearmL].b);
		if (ex.hand_valid[side])
		{
			const double t = twist_between(ua_b, s.rest_frame[ua], fa_b, s.rest_frame[fa]);
			const double share = shared_twist(t, r);
			ua_b = rolled(ua_b, share * kTwistShoulder);
			fa_b = rolled(fa_b, share * (kTwistShoulder + kTwistElbow) - t);
		}
		target(ua, M(rig.shoulder[side]), turned(ua_b, s.rest_frame[ua], s.rest_g[s.bone[ua]]));
		target(fa, M(rig.elbow[side]), turned(fa_b, s.rest_frame[fa], s.rest_g[s.bone[fa]]));
		if (ex.hand_valid[side])
		{
			Basis h = basis_b(f, ex.hand[side]);
			if (ex.hand_pitch != 0.0) h = mul(h, rot_x(ex.hand_pitch));
			target(ha, M(rig.wrist[side]), turned(h, s.rest_frame[ha], s.rest_g[s.bone[ha]]));
		}
		else    // no controller: the hand stays in line with the forearm
			target(ha, M(rig.wrist[side]), turned(fa_b, s.rest_frame[fa], s.rest_g[s.bone[ha]]));
		const Basis th_b = basis_b(f, rig.parts[r ? brg::ThighR : brg::ThighL].b);
		const Basis sh_b = basis_b(f, rig.parts[r ? brg::ShinR : brg::ShinL].b);
		target(th, M(rig.hip[side]), turned(th_b, s.rest_frame[th], s.rest_g[s.bone[th]]));
		target(sh, M(rig.knee[side]), turned(sh_b, s.rest_frame[sh], s.rest_g[s.bone[sh]]));
		target(ft, M(rig.ankle[side]), s.rest_g[s.bone[ft]]);       // the boot stays flat, facing the body's way
	}

	// fingers: spread, twist and curl about the bone's own z, y and x, on top of its rest turn
	std::vector<double> curl(s.count, 0.0), spread(s.count, 0.0), twist(s.count, 0.0);
	for (int side = 0; side < 2; ++side) for (int fi = 0; fi < 5; ++fi) for (int j = 0; j < 3; ++j)
	{
		const int i = s.finger[side][fi][j];
		if (i >= 0) { curl[i] = ex.curl[side][fi][j]; spread[i] = ex.spread[side][fi][j]; twist[i] = ex.twist[side][fi][j]; }
	}

	// walk the bones in order, parents first, keeping where each one ends up
	std::vector<Vec> pp(s.count);
	std::vector<Basis> pg(s.count);
	for (int i = 0; i < s.count; ++i)
	{
		const int par = s.parent[i];
		const Basis par_g = par < 0 ? brg::identity_basis() : pg[par];
		const Vec par_p = par < 0 ? vec(0, 0, 0) : pp[par];
		if (has[i])
		{
			pg[i] = tg[i]; pp[i] = tp[i];
			out[i].set_q = true; out[i].q = to_quat(orthonormal(mul_t(par_g, tg[i])));
			out[i].set_t = true; out[i].t = apply_t(par_g, tp[i] - par_p);
		}
		else
		{
			Basis local = s.rest_r[i];
			if (curl[i] != 0.0 || spread[i] != 0.0 || twist[i] != 0.0)
			{
				local = mul(local, mul(mul(rot_z(spread[i]), rot_y(twist[i])), rot_x(curl[i])));
				out[i].set_q = true; out[i].q = to_quat(local);
			}
			pg[i] = mul(par_g, local);
			pp[i] = par_p + apply(par_g, s.rest_t[i]);
		}
	}
	if (posed_p) *posed_p = pp;
	if (posed_g) *posed_g = pg;
}

} // namespace bbn
