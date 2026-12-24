// evp_link.h -- the game's half of the link to the Enhanced VR Presence window (EVP), for this engine.
//
// Plain C++17, no engine types: the engine hands in poses and the weapon's name, this file does the two small text files.
// The window and the game share one folder, "evp" beside the program:
//   evp.json         WRITTEN BY THE WINDOW a few times a second. Looked at here every 50 ms; only "fly" is taken so far.
//                    A file older than two seconds means the window is gone: fly goes off by itself.
//   evp_state.json   WRITTEN HERE four times a second, ONLY while the window is there: the weapon in hand (a number and a
//                    plain name), the tabs this game answers, and the head, the gun and both hands in the room (metres,
//                    +Y up, then the turn x y z w).
// The folder is made once at the start (empty, a few bytes), so the window has somewhere to write.
#pragma once

#include <chrono>
#include <cmath>
#include <cstdio>
#include <filesystem>
#include <fstream>
#include <sstream>
#include <string>
#include <system_error>

namespace evp
{
	const double kPollSec = 0.05;		// how often evp.json is looked at
	const double kStateSec = 0.25;		// how often evp_state.json is written
	const double kStaleSec = 2.0;		// an evp.json older than this = the window is gone

	struct Pose
	{
		bool ok = false;
		double p[3] = { 0, 0, 0 };		// metres in the room
		double q[4] = { 0, 0, 0, 1 };	// the turn, x y z w
	};

	// A 3x4 pose (rows: right, up, back; last column the place) into place and turn.
	inline Pose FromMatrix(const float m[3][4])
	{
		Pose o;
		o.ok = true;
		o.p[0] = m[0][3]; o.p[1] = m[1][3]; o.p[2] = m[2][3];
		const double m00 = m[0][0], m11 = m[1][1], m22 = m[2][2];
		const double tr = m00 + m11 + m22;
		double x, y, z, w;
		if (tr > 0)
		{
			const double s = std::sqrt(tr + 1.0) * 2;
			w = 0.25 * s; x = (m[2][1] - m[1][2]) / s; y = (m[0][2] - m[2][0]) / s; z = (m[1][0] - m[0][1]) / s;
		}
		else if (m00 > m11 && m00 > m22)
		{
			const double s = std::sqrt(1.0 + m00 - m11 - m22) * 2;
			w = (m[2][1] - m[1][2]) / s; x = 0.25 * s; y = (m[0][1] + m[1][0]) / s; z = (m[0][2] + m[2][0]) / s;
		}
		else if (m11 > m22)
		{
			const double s = std::sqrt(1.0 + m11 - m00 - m22) * 2;
			w = (m[0][2] - m[2][0]) / s; x = (m[0][1] + m[1][0]) / s; y = 0.25 * s; z = (m[1][2] + m[2][1]) / s;
		}
		else
		{
			const double s = std::sqrt(1.0 + m22 - m00 - m11) * 2;
			w = (m[1][0] - m[0][1]) / s; x = (m[0][2] + m[2][0]) / s; y = (m[1][2] + m[2][1]) / s; z = 0.25 * s;
		}
		o.q[0] = x; o.q[1] = y; o.q[2] = z; o.q[3] = w;
		return o;
	}

	// A stable number for a weapon's name (the window keys its files by a number and shows the name): never 0.
	inline unsigned GunNumber(const std::string& name)
	{
		if (name.empty()) return 0;
		unsigned h = 2166136261u;
		for (unsigned char c : name) { h ^= (unsigned)((c >= 'A' && c <= 'Z') ? c + 32 : c); h *= 16777619u; }
		h &= 0x7fffffffu;
		return h ? h : 1;
	}

	// "key": true / false anywhere in a small flat json text. Returns false when the key is not there or not a yes/no.
	inline bool FindBool(const std::string& text, const char* key, bool* out)
	{
		const std::string want = std::string("\"") + key + "\"";
		size_t at = text.find(want);
		if (at == std::string::npos) return false;
		at += want.size();
		while (at < text.size() && (text[at] == ' ' || text[at] == '\t' || text[at] == ':' || text[at] == '\r' || text[at] == '\n')) at++;
		if (text.compare(at, 4, "true") == 0) { *out = true; return true; }
		if (text.compare(at, 5, "false") == 0) { *out = false; return true; }
		return false;
	}

	inline std::string Escaped(const std::string& s)
	{
		std::string o;
		for (unsigned char c : s)
		{
			if (c == '"' || c == '\\') { o += '\\'; o += (char)c; }
			else if (c < 0x20) o += ' ';
			else o += (char)c;
		}
		return o;
	}

	struct State
	{
		bool fly = false;
		std::string gunname;			// the weapon's class name, "" = none in hand
		Pose head_kept;					// the head the game uses (while flying: as it was when fly came on)
		Pose head_real;					// the head as the headset says (the flying camera)
		Pose gun, rhand, lhand;			// the weapon hand's controller, the right and the left controller
		std::string zones;				// the weapon's zones, ready as json rows ({"id":..,"w":[..],"r":..}, comma between), "" = none
		std::string spots;				// the body's spots (the right hip), the same shape
		bool puppet = false, lg = false;	// the window has the off hand; its grip button counts as held
		std::string zone;				// the row that hand is on
		std::string more;				// the hands' spots, poses and bends and the weapon's moves, ready as json ("key":value, ...,)
	};

	inline std::string PoseJson(const char* key, const Pose& p)
	{
		if (!p.ok) return "";
		char s[200];
		std::snprintf(s, sizeof(s), "\"%s\":[%.4f,%.4f,%.4f,%.5f,%.5f,%.5f,%.5f],", key, p.p[0], p.p[1], p.p[2], p.q[0], p.q[1], p.q[2], p.q[3]);
		return s;
	}

	// The whole state file's text. The places are the room's: with "cam_w" and "hmd_room" the same head, the window's
	// world-to-room map is the room itself (the same choice as The Darkness's part made).
	inline std::string StateJson(const State& st)
	{
		char head[600];
		std::snprintf(head, sizeof(head),
			"{\"game\":\"ashes-2063\",\"engine\":\"gzdoomvr\",\"tabs\":[\"freeze\",\"game\",\"zones\",\"poses\"],\"gun\":%u,\"gunname\":\"%s\",\"puppet\":%s,\"fly\":%s,"
			"\"hands\":true,\"lg\":%s,\"mag\":0,\"dock\":0,\"zone\":\"%s\",",
			GunNumber(st.gunname), Escaped(st.gunname).c_str(), st.puppet ? "true" : "false", st.fly ? "true" : "false", st.lg ? "true" : "false", Escaped(st.zone).c_str());
		std::string out = head;
		out += st.more;
		out += PoseJson("cam_w", st.head_kept);
		out += PoseJson("hmd_room", st.head_kept);
		out += PoseJson("fly_w", st.head_real);
		out += PoseJson("gun_w", st.gun);
		out += PoseJson("rhand_w", st.rhand);
		out += PoseJson("lhand_w", st.lhand);
		out += "\"spots\":[" + st.spots + "],\"zones\":[" + st.zones + "]}\n";
		return out;
	}

	class Link
	{
	public:
		// The folder that holds "evp" (the program's own folder). Call once; safe to call again.
		void SetProgramFolder(const std::string& utf8)
		{
			std::error_code ec;
			dir_ = std::filesystem::u8path(utf8) / "evp";
			std::filesystem::create_directory(dir_, ec);		// already there, or not allowed: both fine
		}

		// Call every frame with a clock in seconds. Returns true when the window's say changed (for one log line).
		bool Poll(double now)
		{
			if (dir_.empty() || now - lastPoll_ < kPollSec) return false;
			lastPoll_ = now;
			bool here = false, fly = false;
			std::error_code ec;
			const auto file = dir_ / "evp.json";
			const auto when = std::filesystem::last_write_time(file, ec);
			if (!ec)
			{
				const double age = std::chrono::duration<double>(std::filesystem::file_time_type::clock::now() - when).count();
				if (age <= kStaleSec)
				{
					here = true;
					std::ifstream f(file, std::ios::binary);
					std::stringstream ss;
					ss << f.rdbuf();
					bool b = false;
					// a half-written file reads as "no word yet": keep what was said before, look again next time
					if (FindBool(ss.str(), "fly", &b)) fly = b; else fly = fly_;
				}
			}
			const bool changed = here != here_ || fly != fly_;
			here_ = here;
			fly_ = here && fly;
			return changed;
		}

		bool AppHere() const { return here_; }
		bool Fly() const { return fly_; }

		// Writes evp_state.json when it is due and the window is there. Returns true when a file was written.
		bool Write(double now, const State& st)
		{
			if (!here_ || dir_.empty() || now - lastState_ < kStateSec) return false;
			lastState_ = now;
			const auto side = dir_ / "evp_state.json.new";
			const auto file = dir_ / "evp_state.json";
			{
				std::ofstream f(side, std::ios::binary | std::ios::trunc);
				if (!f) return false;
				f << StateJson(st);
			}
			std::error_code ec;
			std::filesystem::rename(side, file, ec);		// replaces the old one whole, so the window never reads half
			if (ec) { writeFails_++; return false; }
			writes_++;
			return true;
		}

		int Writes() const { return writes_; }
		int WriteFails() const { return writeFails_; }

	private:
		std::filesystem::path dir_;
		double lastPoll_ = -1e9, lastState_ = -1e9;
		bool here_ = false, fly_ = false;
		int writes_ = 0, writeFails_ = 0;
	};
}
