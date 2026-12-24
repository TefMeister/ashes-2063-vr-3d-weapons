// evp_zones.h -- the zone files of the Enhanced VR Presence window, the game's half, and the small maths of a zone.
//
// Plain C++17, no engine types (tested on its own: engine/run_evp_zones_test.bat in the Ashes repo).
//   zones.json       WRITTEN BY THE WINDOW: per weapon number ("1672933526") over "default": each zone's place in the
//                    weapon's own axes and its size:  "grip": { "x": .., "y": .., "z": .., "r": .. }   metres;
//                    +x = to the weapon's LEFT, y = up, z = forward. A weapon's own x / y / z win over "default" (all
//                    three together), r likewise by itself. No entry at all = the built-in numbers handed in.
//   zones_open.json  WRITTEN BY THE WINDOW: { "key": "<row>", "t": <unix seconds> }: the row that is open, whose sphere
//                    the game draws. Rewritten once a second while one is open; a file older than three seconds, or an
//                    empty key, = none.
#pragma once

#include <chrono>
#include <cmath>
#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <map>
#include <memory>
#include <sstream>
#include <string>
#include <system_error>
#include <vector>

namespace evpz
{
	// ---- a very small reader for the window's json: objects, lists, numbers and texts are kept; the rest is stepped over ----
	struct Node
	{
		bool isNum = false, isObj = false, isStr = false, isList = false;
		double num = 0;
		std::string str;
		std::map<std::string, std::unique_ptr<Node>> kids;
		std::vector<std::unique_ptr<Node>> list;
		const Node* Kid(const std::string& k) const
		{
			auto it = kids.find(k);
			return it == kids.end() ? nullptr : it->second.get();
		}
	};

	class Reader
	{
	public:
		explicit Reader(const std::string& t) : s(t) {}
		bool ok = true;
		std::unique_ptr<Node> Value(int depth = 0)
		{
			auto n = std::make_unique<Node>();
			Space();
			if (at >= s.size() || depth > 16) { ok = false; return n; }
			const char c = s[at];
			if (c == '{')
			{
				n->isObj = true;
				at++;
				Space();
				if (at < s.size() && s[at] == '}') { at++; return n; }
				while (ok)
				{
					Space();
					std::string key;
					if (!Text(&key)) { ok = false; break; }
					Space();
					if (at >= s.size() || s[at] != ':') { ok = false; break; }
					at++;
					n->kids[key] = Value(depth + 1);
					Space();
					if (at < s.size() && s[at] == ',') { at++; continue; }
					if (at < s.size() && s[at] == '}') { at++; break; }
					ok = false;
				}
			}
			else if (c == '[')
			{
				n->isList = true;
				at++;
				Space();
				if (at < s.size() && s[at] == ']') { at++; return n; }
				while (ok)
				{
					n->list.push_back(Value(depth + 1));
					Space();
					if (at < s.size() && s[at] == ',') { at++; continue; }
					if (at < s.size() && s[at] == ']') { at++; break; }
					ok = false;
				}
			}
			else if (c == '"') { n->isStr = Text(&n->str); if (!n->isStr) ok = false; }
			else
			{
				const size_t from = at;
				while (at < s.size() && s[at] != ',' && s[at] != '}' && s[at] != ']' && s[at] != ' ' && s[at] != '\n' && s[at] != '\r' && s[at] != '\t') at++;
				const std::string word = s.substr(from, at - from);
				if (word.empty()) { ok = false; return n; }
				char* end = nullptr;
				const double v = std::strtod(word.c_str(), &end);
				if (end != word.c_str() && *end == 0) { n->isNum = true; n->num = v; }
				else if (word != "true" && word != "false" && word != "null") ok = false;
			}
			return n;
		}

	private:
		const std::string& s;
		size_t at = 0;
		void Space() { while (at < s.size() && (s[at] == ' ' || s[at] == '\n' || s[at] == '\r' || s[at] == '\t')) at++; }
		bool Text(std::string* out)
		{
			if (at >= s.size() || s[at] != '"') return false;
			at++;
			while (at < s.size() && s[at] != '"')
			{
				if (s[at] == '\\' && at + 1 < s.size()) at++;
				*out += s[at++];
			}
			if (at >= s.size()) return false;
			at++;
			return true;
		}
	};

	inline std::unique_ptr<Node> Parse(const std::string& text)
	{
		Reader r(text);
		auto n = r.Value();
		if (!r.ok || !n->isObj) return nullptr;
		return n;
	}

	// ---- a zone ----
	struct Zone
	{
		double x = 0, y = 0, z = 0;		// metres in the weapon's axes as the window means them: +x left, y up, z forward
		double r = 0.10;				// its size
		bool fromFile = false;			// any of it came from zones.json
	};

	// The zone `key` for weapon `gun`, starting from the built-in numbers.
	inline Zone Lookup(const Node* all, unsigned gun, const std::string& key, Zone builtIn)
	{
		Zone z = builtIn;
		if (all == nullptr) return z;
		const Node* layers[2] = { all->Kid("default"), all->Kid(std::to_string(gun)) };
		for (const Node* layer : layers)
		{
			const Node* e = layer ? layer->Kid(key) : nullptr;
			if (e == nullptr) continue;
			const Node* x = e->Kid("x"); const Node* y = e->Kid("y"); const Node* zz = e->Kid("z"); const Node* r = e->Kid("r");
			if (x && y && zz && x->isNum && y->isNum && zz->isNum) { z.x = x->num; z.y = y->num; z.z = zz->num; z.fromFile = true; }
			if (r && r->isNum && r->num > 0) { z.r = r->num; z.fromFile = true; }
		}
		return z;
	}

	// ---- the two files, looked at no more often than every 50 ms ----
	class Files
	{
	public:
		void SetFolder(const std::filesystem::path& evpFolder) { dir_ = evpFolder; }

		// Returns true when zones.json was read anew.
		bool Poll(double now)
		{
			if (dir_.empty() || now - last_ < 0.05) return false;
			last_ = now;
			bool anew = false;
			std::error_code ec;
			const auto zf = dir_ / "zones.json";
			const auto when = std::filesystem::last_write_time(zf, ec);
			if (ec) { if (zones_) { zones_.reset(); anew = true; } haveWhen_ = false; }
			else if (!haveWhen_ || when != when_)
			{
				auto n = Parse(Slurp(zf));
				if (n) { zones_ = std::move(n); when_ = when; haveWhen_ = true; reads_++; anew = true; }		// half-written: keep the old, look again
			}
			open_.clear();
			const auto of = dir_ / "zones_open.json";
			const auto owhen = std::filesystem::last_write_time(of, ec);
			if (!ec)
			{
				const double age = std::chrono::duration<double>(std::filesystem::file_time_type::clock::now() - owhen).count();
				if (age <= 3.0)
				{
					auto n = Parse(Slurp(of));
					const Node* k = n ? n->Kid("key") : nullptr;
					if (k && k->isStr) open_ = k->str; else open_ = lastOpen_;		// half-written: the last word stands
				}
			}
			lastOpen_ = open_;
			return anew;
		}

		const Node* Zones() const { return zones_.get(); }
		const std::string& Open() const { return open_; }
		int Reads() const { return reads_; }

	private:
		static std::string Slurp(const std::filesystem::path& f)
		{
			std::ifstream i(f, std::ios::binary);
			std::stringstream ss;
			ss << i.rdbuf();
			return ss.str();
		}
		std::filesystem::path dir_;
		double last_ = -1e9;
		std::unique_ptr<Node> zones_;
		std::filesystem::file_time_type when_;
		bool haveWhen_ = false;
		std::string open_, lastOpen_;
		int reads_ = 0;
	};

	// ---- the body's turn: follows the head only once the head has turned further than `slack` degrees from it ----
	inline double FollowYaw(double bodyDeg, double headDeg, double slackDeg)
	{
		double d = std::fmod(headDeg - bodyDeg + 540.0, 360.0) - 180.0;
		if (d > slackDeg) bodyDeg += d - slackDeg;
		else if (d < -slackDeg) bodyDeg += d + slackDeg;
		return std::fmod(bodyDeg + 540.0, 360.0) - 180.0;
	}

	// ---- in a zone or not, with a little give so a hand on the edge does not flicker in and out ----
	inline bool Inside(bool was, double dist, double r) { return dist <= (was ? r * 1.15 : r); }

	// ---- is the off hand holding the weapon? (Ashes, Tefa 2026-12-17: both hands on every weapon, the off hand's
	// grip button LETS GO.) The button held: never. `always`: on whenever the button is up. Otherwise the hold starts
	// with the hand in the weapon's grip zone and then stays, wherever the hand goes, until the button lets go. ----
	inline bool GripHold(bool held, bool inZone, bool letGoButton, bool always)
	{
		if (letGoButton) return false;
		return always || held || inZone;
	}
}
