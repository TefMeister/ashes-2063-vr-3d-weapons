"""Free 3D models for the Ashes sprite things: look up authors and licence, make a side-by-side sheet, download.

    python free_models.py sheet [--refs <Meshy refs folder>]   our picture beside each match's own preview
                                                               -> <refs>/000 free model matches.png
    python free_models.py credits                              writes the CREDITS block (world/FREE_MODELS_CREDITS.md)
    python free_models.py get <n> [<n> ...]                    downloads the matched model (glTF, 1k textures) into
                                                               the thing's refs folder as free_<id>/
The match list is free_models.json (hand-made 2026-11-30). Poly Haven's public API is used (no key, no login).
"""
import io
import json
import os
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
MATCHES = json.load(open(os.path.join(HERE, "free_models.json"), encoding="utf-8"))["matches"]
REFS = os.path.join(os.path.expanduser("~"), "Desktop", "Ashes Meshy refs")
UA = {"User-Agent": "ashes-cube-mod-asset-matcher/1.0"}
PH = "https://api.polyhaven.com"


def fetch(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        return r.read()


def info(m):
    if m["source"] == "polyhaven":
        d = json.loads(fetch(f"{PH}/info/{m['id']}"))
        return dict(title=d.get("name", m["id"]), authors=", ".join(d.get("authors", {})), licence="CC0",
                    page=f"https://polyhaven.com/a/{m['id']}",
                    thumb=f"https://cdn.polyhaven.com/asset_img/thumbs/{m['id']}.png?width=256&height=256")
    raise SystemExit("unknown source " + m["source"])


def folder_for(refs, n):
    hits = [d for d in os.listdir(refs) if d.startswith(f"{int(n):03d} ")]
    return os.path.join(refs, hits[0]) if hits else None


def sheet(refs):
    from PIL import Image, ImageDraw
    cw, ch = 520, 290
    S = Image.new("RGB", (cw * 2, ch * len(MATCHES)), (255, 255, 255))
    d = ImageDraw.Draw(S)
    for row, m in enumerate(MATCHES):
        y = row * ch
        f = folder_for(refs, m["n"])
        if f and os.path.exists(os.path.join(f, "front_white.png")):
            a = Image.open(os.path.join(f, "front_white.png")).convert("RGB")
            a.thumbnail((240, 240))
            S.paste(a, (10, y + 10))
        try:
            i = info(m)
            b = Image.open(io.BytesIO(fetch(i["thumb"]))).convert("RGBA")
            bg = Image.new("RGB", b.size, (255, 255, 255))
            bg.paste(b, mask=b.split()[3])
            bg.thumbnail((240, 240))
            S.paste(bg, (260, y + 10))
            label = f"{m['n']:03d} {m['thing']}  ->  {i['title']} ({m['fit']})"
        except Exception as e:  # noqa: BLE001
            label = f"{m['n']:03d} {m['thing']}  ->  {m['id']}: no preview ({e})"
        d.text((10, y + 255), label + (f"  change: {m['change']}" if m.get("change") else ""), fill=(0, 0, 0))
        d.line((0, y + ch - 2, cw * 2, y + ch - 2), fill=(200, 200, 200))
    out = os.path.join(refs, "000 free model matches.png")
    S.save(out)
    print("sheet:", out)


def credits():
    lines = ["# Free 3D models used for the cube things", "",
             "Each of these is a free model, turned into cubes for this mod. Thank you to every author.", "",
             "| Thing | Model | Author(s) | Licence |", "| --- | --- | --- | --- |"]
    seen = set()
    for m in MATCHES:
        i = info(m)
        lines.append(f"| {m['thing']} | [{i['title']}]({i['page']}) (Poly Haven) | {i['authors']} | {i['licence']} |")
        seen.add(m["id"])
    lines += ["", "Poly Haven (https://polyhaven.com): free CC0 models; credit is not required, given gladly.",
              "If you made one of these and want it credited differently or taken out, please open an issue."]
    p = os.path.join(HERE, "FREE_MODELS_CREDITS.md")
    open(p, "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")
    print("credits:", p, len(seen), "models")


def get(refs, numbers):
    for n in numbers:
        for m in [x for x in MATCHES if x["n"] == int(n)]:
            f = folder_for(refs, n)
            files = json.loads(fetch(f"{PH}/files/{m['id']}"))
            gl = files["gltf"]["1k"]["gltf"]
            out = os.path.join(f, f"free_{m['id']}")
            os.makedirs(out, exist_ok=True)
            open(os.path.join(out, os.path.basename(gl["url"])), "wb").write(fetch(gl["url"]))
            for rel, inc in gl.get("include", {}).items():
                p = os.path.join(out, rel)
                os.makedirs(os.path.dirname(p), exist_ok=True)
                open(p, "wb").write(fetch(inc["url"]))
            json.dump(dict(m, **info(m)), open(os.path.join(out, "source.json"), "w"), indent=1)
            print(f"{n}: {m['id']} -> {out}")


if __name__ == "__main__":
    a = sys.argv[1:]
    refs = REFS
    if "--refs" in a:
        i = a.index("--refs")
        refs = a[i + 1]
        del a[i:i + 2]
    if not a:
        sys.exit(__doc__)
    {"sheet": lambda: sheet(refs), "credits": credits, "get": lambda: get(refs, a[1:])}[a[0]]()
