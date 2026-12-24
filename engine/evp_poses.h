// evp_poses.h -- finger poses and a reload under the slider of the Enhanced VR Presence window, the game's half (2026-12-24).
//
// Plain C++17, no engine types (tested on its own: engine/run_evp_poses_test.bat in the Ashes repo). Read here:
//   evp/evp.json        what the window says: "puppet" (the hand is the window's), "move", "step" 0..60, "zone", "lg",
//                       "show_spot": {"hand": "l", "spot": "front grip"}. Older than two seconds = the window is gone.
//   evp/tracks.json     { "<weapon number>": { "reload": { "steps": 60, "keys": [ {"at": 20, "pos": [x,y,z], "rot": [x,y,z]} ] } } }
//                       how far the left hand is moved and turned at that point of the reload: metres and degrees in the
//                       weapon's axes as the window means them (+x left, y up, z forward), straight from key to key.
//   hand_poser/guns/<name>.json   { "joints": { "L_IndexF1": [rotate, separate, curl], ... } } degrees. The names: "<weapon>" the
//                       right hand on the grip; "<weapon> @ trigger pulled"; "<weapon> @ front grip" the left hand on the weapon;
//                       "<weapon> @ free"; "<weapon> @ reload" and "<weapon> @ reload @ 20" (at that key); "no gun @ empty hand".
// A reload's own places and fingers come from HANDHOLD.json (hand_holds.h); what the window makes is laid over them as a
// DIFFERENCE at each key, so a pose saved at a key shows exactly as saved there, and between keys the reload goes on.
#pragma once

#include "hand_holds.h"

#include <algorithm>
#include <cstdio>

namespace evpo
{
	const double kSteps = 60;
	const char* const kReload = "reload";				// the move's name and the spot's

	struct Say
	{
		bool here = false, puppet = false, lg = false;
		std::string move, zone, showHand, showSpot;
		double step = 0;
		bool Reload() const { return here && puppet && move == kReload; }
	};

	// ---- the pose file ----
	inline const char* JointName(int f, int j)			// f: 0 = the thumb .. 4 = the little finger
	{
		static const char* const names[5][3] = { { "Thumb1", "Thumb2", "Thumb3" }, { "IndexF1", "IndexF2", "IndexF3" }, { "MiddleF1", "MiddleF2", "MiddleF3" },
			{ "RingF1", "RingF2", "RingF3" }, { "PinkyF1", "PinkyF2", "PinkyF3" } };
		return names[f][j];
	}
	// The file's x is our twist, y our spread, z our curl; the right hand's x and z have the other sign.
	inline bool ReadPose(const std::string& text, bool left, hho::Bends& b)
	{
		auto n = evpz::Parse(text);
		const evpz::Node* joints = n ? n->Kid("joints") : nullptr;
		if (joints == nullptr) return false;
		bool any = false;
		const double s = left ? 1 : -1;
		for (int f = 0; f < 5; ++f) for (int j = 0; j < 3; ++j)
		{
			double v[3];
			if (!hho::Book::Numbers(joints->Kid(std::string(left ? "L_" : "R_") + JointName(f, j)), 3, v)) continue;
			b.a[f][j][0] = s * v[2]; b.a[f][j][1] = v[1]; b.a[f][j][2] = s * v[0];
			any = true;
		}
		return any;
	}
	// The 45 numbers of a hand for evp_state.json: index .. little finger, then the thumb.
	inline std::string Joints(const hho::Bends& b, bool left)
	{
		std::string out = "[";
		const double s = left ? 1 : -1;
		for (int k = 0; k < 5; ++k)
		{
			const int f = (k + 1) % 5;
			for (int j = 0; j < 3; ++j)
			{
				char t[64];
				std::snprintf(t, sizeof(t), "%s%.1f,%.1f,%.1f", k + j ? "," : "", s * b.a[f][j][2], b.a[f][j][1], s * b.a[f][j][0]);
				out += t;
			}
		}
		return out + "]";
	}
	inline hho::Bends operator-(hho::Bends a, const hho::Bends& b) { for (int i = 0; i < 45; ++i) a.a[i / 9][(i / 3) % 3][i % 3] -= b.a[i / 9][(i / 3) % 3][i % 3]; return a; }
	inline hho::Bends operator+(hho::Bends a, const hho::Bends& b) { for (int i = 0; i < 45; ++i) a.a[i / 9][(i / 3) % 3][i % 3] += b.a[i / 9][(i / 3) % 3][i % 3]; return a; }
	inline hho::Bends none() { hho::Bends b; for (int i = 0; i < 45; ++i) b.a[i / 9][(i / 3) % 3][i % 3] = 0; return b; }

	// ---- the keys ----
	struct Key { double at = 0; double pos[3] = { 0, 0, 0 }, rot[3] = { 0, 0, 0 }; };
	inline std::vector<Key> ReadKeys(const evpz::Node* tracks, unsigned gun, const char* move)
	{
		std::vector<Key> out;
		const evpz::Node* g = tracks ? tracks->Kid(std::to_string(gun)) : nullptr;
		const evpz::Node* m = g ? g->Kid(move) : nullptr;
		const evpz::Node* keys = m ? m->Kid("keys") : nullptr;
		if (keys == nullptr || !keys->isList) return out;
		for (const auto& k : keys->list)
		{
			Key e;
			const evpz::Node* at = k->Kid("at");
			if (at == nullptr || !at->isNum || !hho::Book::Numbers(k->Kid("pos"), 3, e.pos)) continue;
			e.at = at->num;
			if (!hho::Book::Numbers(k->Kid("rot"), 3, e.rot)) e.rot[0] = e.rot[1] = e.rot[2] = 0;
			out.push_back(e);
		}
		std::sort(out.begin(), out.end(), [](const Key& a, const Key& b) { return a.at < b.at; });
		return out;
	}
	// Moved and turned by the keys at `step`: the window's axes (+x left, z forward) into the weapon's (x right, z back).
	inline hho::Place Nudged(hho::Place p, const std::vector<Key>& keys, double step)
	{
		if (keys.empty()) return p;
		size_t i = 0;
		while (i + 1 < keys.size() && keys[i + 1].at <= step) i++;
		const Key& a = keys[i]; const Key& b = keys[i + 1 < keys.size() ? i + 1 : i];
		double t = b.at > a.at ? (step - a.at) / (b.at - a.at) : 0;
		t = t < 0 ? 0 : t > 1 ? 1 : t;
		double pos[3], rot[3];
		for (int k = 0; k < 3; ++k) { pos[k] = a.pos[k] + (b.pos[k] - a.pos[k]) * t; rot[k] = a.rot[k] + (b.rot[k] - a.rot[k]) * t; }
		p.p = p.p + brg::vec(-pos[0], pos[1], -pos[2]);
		p.q = bbn::to_quat(bbn::mul(bbn::to_basis(hho::turn_of(-rot[0], rot[1], -rot[2])), bbn::to_basis(p.q)));
		return p;
	}
	// Fingers laid over a move: at each key that has a pose of its own the difference to the move's own fingers there, straight
	// between those keys, nothing at the ends unless they have one.
	struct Laid { double at; hho::Bends diff; };
	inline hho::Bends LaidOver(const hho::Bends& own, std::vector<Laid> keys, double step)
	{
		if (keys.empty()) return own;
		std::sort(keys.begin(), keys.end(), [](const Laid& a, const Laid& b) { return a.at < b.at; });
		if (keys.front().at > 0) keys.insert(keys.begin(), Laid{ 0, none() });
		if (keys.back().at < kSteps) keys.push_back(Laid{ kSteps, none() });
		size_t i = 0;
		while (i + 2 < keys.size() && keys[i + 1].at <= step) i++;
		const Laid& a = keys[i]; const Laid& b = keys[i + 1 < keys.size() ? i + 1 : i];
		double t = b.at > a.at ? (step - a.at) / (b.at - a.at) : 0;
		t = t < 0 ? 0 : t > 1 ? 1 : t;
		return own + hho::blend(a.diff, b.diff, t);
	}

	// ---- the files, looked at a few times a second while the window is there, else now and then ----
	class Files
	{
	public:
		void SetProgramFolder(const std::filesystem::path& p) { evp_ = p / "evp"; guns_ = p / "hand_poser" / "guns"; }

		// Every frame. True when the window's word changed.
		bool Poll(double now)
		{
			if (evp_.empty() || now - last_ < 0.05) return false;
			last_ = now;
			const Say was = say_;
			std::error_code ec;
			const auto file = evp_ / "evp.json";
			const auto when = std::filesystem::last_write_time(file, ec);
			const bool here = !ec && std::chrono::duration<double>(std::filesystem::file_time_type::clock::now() - when).count() <= 2.0;
			if (!here) say_ = Say();
			else
			{
				const std::string text = Slurp(file);
				if (auto n = evpz::Parse(text))						// half-written: the last word stands
				{
					Say s;
					s.here = true;
					Yes(text, "puppet", s.puppet); Yes(text, "lg", s.lg);
					if (const evpz::Node* k = n->Kid("move")) s.move = k->str;
					if (const evpz::Node* k = n->Kid("zone")) s.zone = k->str;
					if (const evpz::Node* k = n->Kid("step")) if (k->isNum) s.step = k->num < 0 ? 0 : k->num > kSteps ? kSteps : k->num;
					if (const evpz::Node* k = n->Kid("show_spot"))
					{
						if (const evpz::Node* h = k->Kid("hand")) s.showHand = h->str;
						if (const evpz::Node* h = k->Kid("spot")) s.showSpot = h->str;
					}
					say_ = s;
				}
				else say_.here = true;
			}
			if (now - lastTracks_ >= (say_.here ? 0.1 : 5.0))
			{
				lastTracks_ = now;
				const auto tf = evp_ / "tracks.json";
				const auto tw = std::filesystem::last_write_time(tf, ec);
				if (ec) { if (tracks_) { tracks_.reset(); rev_++; } haveTracks_ = false; }
				else if (!haveTracks_ || tw != tracksWhen_)
				{
					auto n = evpz::Parse(Slurp(tf));
					if (n) { tracks_ = std::move(n); tracksWhen_ = tw; haveTracks_ = true; rev_++; }
				}
			}
			return was.here != say_.here || was.puppet != say_.puppet || was.move != say_.move || was.step != say_.step || was.showHand != say_.showHand || was.showSpot != say_.showSpot;
		}

		const Say& Said() const { return say_; }
		const evpz::Node* Tracks() const { return tracks_.get(); }
		int Rev() const { return rev_; }					// goes up whenever a pose or the keys were read anew

		// A pose by its name for one hand, or null when there is no such file.
		const hho::Bends* Pose(const std::string& name, bool left, double now)
		{
			if (guns_.empty() || name.empty()) return nullptr;
			One& o = poses_[(left ? "L " : "R ") + name];
			if (now - o.looked >= (say_.here ? 0.2 : 5.0))
			{
				o.looked = now;
				std::error_code ec;
				const auto file = guns_ / std::filesystem::u8path(Safe(name) + ".json");
				const auto when = std::filesystem::last_write_time(file, ec);
				if (ec) { if (o.have) { o.have = false; rev_++; } o.known = false; }
				else if (!o.known || when != o.when)
				{
					hho::Bends b = none();
					const std::string text = Slurp(file);
					if (evpz::Parse(text)) { o.have = ReadPose(text, left, b); o.b = b; o.when = when; o.known = true; rev_++; }
				}
			}
			return o.have ? &o.b : nullptr;
		}

	private:
		struct One { double looked = -1e9; bool have = false, known = false; std::filesystem::file_time_type when; hho::Bends b; };
		static std::string Safe(std::string s) { for (char& c : s) if (std::string("<>:\"/\\|?*").find(c) != std::string::npos) c = '_'; return s; }
		static std::string Slurp(const std::filesystem::path& f) { std::ifstream i(f, std::ios::binary); std::stringstream ss; ss << i.rdbuf(); return ss.str(); }
		static void Yes(const std::string& text, const char* key, bool& out)
		{
			size_t at = text.find(std::string("\"") + key + "\"");
			if (at == std::string::npos) return;
			at = text.find(':', at);
			if (at == std::string::npos) return;
			at = text.find_first_not_of(" \t\r\n", at + 1);
			out = at != std::string::npos && text.compare(at, 4, "true") == 0;
		}
		std::filesystem::path evp_, guns_;
		double last_ = -1e9, lastTracks_ = -1e9;
		Say say_;
		std::unique_ptr<evpz::Node> tracks_;
		std::filesystem::file_time_type tracksWhen_;
		bool haveTracks_ = false;
		std::map<std::string, One> poses_;
		int rev_ = 0;
	};
}
