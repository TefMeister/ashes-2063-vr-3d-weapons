"""repack.py <pk3> <archive name>=<file> ...: rebuild a pk3 with some entries replaced (zip cannot replace in place).
Made 2026-11-29 (Workshop): changing one script must not need the 3.5-minute cube rebuild."""
import sys, zipfile, os, shutil
pk3, pairs = sys.argv[1], dict(a.split('=', 1) for a in sys.argv[2:])
tmp = pk3 + '.tmp'
with zipfile.ZipFile(pk3) as src, zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as dst:
    for info in src.infolist():
        if info.filename not in pairs:
            dst.writestr(info, src.read(info.filename))
    for arc, f in pairs.items():
        dst.write(f, arc)
shutil.move(tmp, pk3)
print('repacked', pk3, sorted(pairs))
