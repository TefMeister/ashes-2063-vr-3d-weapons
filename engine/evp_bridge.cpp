// evp_bridge.cpp -- the engine's settings on the Enhanced VR Presence window's Game tab.
//
// The window's Game tab lists whatever a game registers with the MCP Game Bridge (evpbridge/bridge.h: a named pipe,
// \\.\pipe\mcp-game-bridge-<process id>, a line per value with its name, type and one plain sentence) and steps the
// settable ones. Here every console setting whose name starts with one of the words in vr_evp_groups ("vr rsqav" at
// first: the engine's VR settings and the whole-body pack's) is offered: vr_floor_offset becomes vr.floor_offset, so
// the tab groups them by that first word.
//
// The pipe is answered on a thread of its own, and console settings belong to the game's thread. So each offered
// setting has a small stand-in number the bridge reads and writes (32 bits, atomic), and EVP_BridgeFrame, on the
// game's thread a few times a second, carries changes across: a stand-in the window changed goes to the console
// ("name value", the same road as typing it), a setting the game changed goes to its stand-in.
#include <string>
#include <vector>
#include <cstring>

#include "c_cvars.h"
#include "c_dispatch.h"
#include "doomtype.h"
#include "printf.h"
#include "version.h"

extern "C" {
#include "evpbridge/bridge.h"
}
#undef max
#undef min

CVAR(String, vr_evp_groups, "vr rsqav", CVAR_ARCHIVE | CVAR_GLOBALCONFIG)	// which settings the window's Game tab is offered: the first words of their names

namespace
{
	const int kMaxOffered = 240;			// the bridge holds 256 values
	const double kCarrySec = 0.1;			// how often changes are carried across
	const double kSettleSec = 0.5;			// the console takes a sent change at its next turn: wait this long before reading the setting back

	struct Offered
	{
		FBaseCVar* cv;
		ECVarType type;
		std::string name;					// the bridge's name: the first '_' turned into '.'
		std::string help;
		union { long i; float f; } stand;	// what the bridge reads and writes
		union { long i; float f; } last;	// what was last agreed with the setting
		double holdUntil = 0;				// a change just sent to the console: the setting is not read back before this
	};

	std::vector<Offered>* offered = nullptr;	// never freed: the bridge keeps pointers into it for the program's life
	bool started = false;
	double lastCarry = -1e9;
	int carriedIn = 0;

	bool Wanted(const char* name, const std::vector<std::string>& groups)
	{
		for (const auto& g : groups)
		{
			if (strnicmp(name, g.c_str(), g.size()) == 0 && name[g.size()] == '_') return true;
		}
		return false;
	}

	void ReadSetting(Offered& o, long* i, float* f)
	{
		UCVarValue v;
		if (o.type == CVAR_Float) { v = o.cv->GetGenericRep(CVAR_Float); *f = v.Float; }
		else if (o.type == CVAR_Bool) { v = o.cv->GetGenericRep(CVAR_Bool); *i = v.Bool ? 1 : 0; }
		else { v = o.cv->GetGenericRep(CVAR_Int); *i = v.Int; }
	}

	void Start()
	{
		started = true;
		std::vector<std::string> groups;
		{
			std::string all = *vr_evp_groups, one;
			for (char c : all + " ")
			{
				if (c == ' ' || c == ',' || c == '\t') { if (!one.empty()) groups.push_back(one); one.clear(); }
				else one += c;
			}
		}
		offered = new std::vector<Offered>();
		offered->reserve(kMaxOffered);
		decltype(cvarMap)::Iterator it(cvarMap);
		decltype(cvarMap)::Pair* pair;
		int skipped = 0;
		while (it.NextPair(pair))
		{
			FBaseCVar* cv = pair->Value;
			if (cv == nullptr || !Wanted(cv->GetName(), groups)) continue;
			if (cv->GetFlags() & (CVAR_NOSET | CVAR_IGNORE)) continue;
			const ECVarType t = cv->GetRealType();
			if (t != CVAR_Bool && t != CVAR_Int && t != CVAR_Float) continue;
			if ((int)offered->size() >= kMaxOffered) { skipped++; continue; }
			Offered o;
			o.cv = cv;
			o.type = t;
			o.name = cv->GetName();
			const size_t us = o.name.find('_');
			if (us != std::string::npos) o.name[us] = '.';
			const char* said = cv->GetDescription().GetChars();
			o.help = (said && *said) ? said : (std::string("console setting ") + cv->GetName());
			if (o.help.find('|') != std::string::npos) o.help = std::string("console setting ") + cv->GetName();
			if (t == CVAR_Bool) o.help += " [switch]";
			o.stand.i = 0; o.last.i = 0;
			long i = 0; float f = 0;
			ReadSetting(o, &i, &f);
			if (t == CVAR_Float) { o.stand.f = f; o.last.f = f; } else { o.stand.i = i; o.last.i = i; }
			offered->push_back(o);
		}
		if (!bridge_start("gzdoomvr", GetVersionString()))
		{
			Printf("EVP: the bridge's pipe could not be opened; the Game tab stays empty\n");
			return;
		}
		bridge_set_api("opengl");
		for (auto& o : *offered)
		{
			const bridge_type bt = o.type == CVAR_Float ? BRIDGE_F32 : o.type == CVAR_Bool ? BRIDGE_BOOL : BRIDGE_I32;
			bridge_var(o.name.c_str(), bt, &o.stand, 1, o.help.c_str());
		}
		Printf("EVP: %d settings offered to the Game tab (groups: %s)%s\n", (int)offered->size(), *vr_evp_groups,
			skipped ? ", some left out: the list is full" : "");
	}
}

// Once per drawn frame, on the game's thread, while the window is there. `inLevel`: the packs' settings exist only once
// the game is loaded, so the list is made at the first frame of play.
void EVP_BridgeFrame(double now, bool inLevel)
{
	if (!started)
	{
		if (!inLevel) return;
		Start();
	}
	if (offered == nullptr || now - lastCarry < kCarrySec) return;
	lastCarry = now;
	bridge_frame_mark();
	for (auto& o : *offered)
	{
		long i = 0; float f = 0;
		ReadSetting(o, &i, &f);
		if (o.type == CVAR_Float)
		{
			const float stand = o.stand.f;
			if (stand != o.last.f)				// the window changed it
			{
				FStringf cmd("%s %.6g", o.cv->GetName(), (double)stand);
				AddCommandString(cmd.GetChars());
				o.last.f = stand;
				o.holdUntil = now + kSettleSec;
				carriedIn++;
			}
			else if (now >= o.holdUntil && f != o.last.f) { o.stand.f = f; o.last.f = f; }	// the game changed it
		}
		else
		{
			const long stand = o.stand.i;
			if (stand != o.last.i)
			{
				FStringf cmd("%s %ld", o.cv->GetName(), stand);
				AddCommandString(cmd.GetChars());
				o.last.i = stand;
				o.holdUntil = now + kSettleSec;
				carriedIn++;
			}
			else if (now >= o.holdUntil && i != o.last.i) { o.stand.i = i; o.last.i = i; }
		}
	}
}

int EVP_BridgeOffered() { return offered ? (int)offered->size() : 0; }
int EVP_BridgeCarriedIn() { return carriedIn; }
