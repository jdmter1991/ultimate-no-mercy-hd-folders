"""Read-only check of the files created by the optional Preview 6 importer."""
import json
from pathlib import Path
import sys


def require(cond, path):
    if not cond:
        raise SystemExit(f"Unexpected Preview 6 data in {path}")


def check(game):
    videos = fallbacks = 0
    for n in range(1, 96):
        sid = f"backlash_p6_{n:03d}"
        root = game / "wrestlers" / "WWF Backlash" / sid
        item = json.loads((root / "wrestler.json").read_text("utf8"))
        require(item["id"] == sid and item["name"].strip(), root)
        require(len(bytes.fromhex(item["moveset"])) == 216, root)
        require(item.get("class") != "women", root)
        fallbacks += item["source"]["unmatched_moves"]
        slots = json.loads((root / "moves.json").read_text())["slots"]
        require(len(slots) == 292 and all(len(s) == 4 for s in slots), root)
        model = root / "model"
        info = json.loads((model / "model.json").read_text())
        require(len(info["costumes"]) == len(item["looks"]) == 4, root)
        for file in info["files"]:
            require((model / file).stat().st_size, model / file)
        for c, outfit in enumerate(info["costumes"]):
            photo = root / (f"photo_c{c}.bin" if c else "photo.bin")
            require(photo.stat().st_size == 2080, photo)
            require((model / outfit["descriptor"]).stat().st_size == 624, root)
            require(outfit.get("skin_palette_runs") is True, model)
            colour = (model / outfit["descriptor"]).read_bytes()[0x256]
            hair = dict(outfit["fields"]).get(0x24e)
            require(colour < 12 and hair is not None, model)
            require(Path(info["files"][hair]).stem.startswith(f"{0x5a7a+colour:04x}_"), model)
            for offset, index in outfit["fields"]:
                if 0x1e0 <= offset <= 0x214:
                    run = [model / f for f in info["files"][index:index+4]]
                    require([f.stat().st_size for f in run] == [1032, 32, 32, 32], model)
                    first = int(run[0].name[:4], 16)
                    require(all(int(f.name[:4], 16) == first+i for i,f in enumerate(run)), model)
                require(0 <= offset < 623 and 0 <= index < len(info["files"]), model)
        for file in ("theme.meta", "theme.bin"):
            require((root / file).stat().st_size > 0, root / file)
        theme = item["source"]["theme"]
        require(theme["bytes"] == (root / "theme.bin").stat().st_size, root)
        require((root / "theme.meta").stat().st_size == 216, root)
        if item["source"].get("video"):
            video = (root / "video.bin").read_bytes()
            require(len(video) == 4624 * 72, root)
            require(all(video[i:i+3] == b"TEX" for i in range(0, len(video), 4624)), root)
            videos += 1
        if n == 66:
            for c in (1, 3):
                alt = root / f"entrance_c{c}"
                require((alt / "video.bin").stat().st_size == 4624*72, alt)
                require((alt / "theme.bin").read_bytes() != (root / "theme.bin").read_bytes(), alt)
    require(videos == 73, game)
    for n in range(1, 17):
        root = game / "content" / "aki_arenas" / f"p6_{n:02d}"
        a = json.loads((root / "arena.json").read_text())
        require((root / "label.bin").stat().st_size == 2096, root)
        require(a.get("has_titantron") and 1 <= len(a["p6_screens"]) <= 2, root)
        require(all(len(s)==6 and min(s[3:5])>0 for s in a["p6_screens"]), root)
        require(len(a["stage_meshes"]) == len(a["stage_pals"]) > 0, root)
        for m, p in zip(a["stage_meshes"], a["stage_pals"]):
            files = root / "rom_files"
            require((files / f"{m:04X}.bin").stat().st_size >= 40, root)
            require((files / f"{p:04X}.bin").stat().st_size == 32, root)
            require((files / f"{p+1:04X}.bin").stat().st_size in (1032, 2056), root)
        for fid in (0x909, 0x90b):
            require((root / "rom_files" / f"{fid:04X}.bin").stat().st_size == 32, root)
    belts = game / "content" / "belts"
    rows = json.loads((belts / "manifest.json").read_text())["belts"]
    p6 = [r for r in rows if r["source_game"] == "backlash_p6"]
    require(len(p6) == 11, belts)
    for r in p6:
        require(r["has_banner"] and r["has_icon"] and r["has_waist"], r["id"])
        for suffix in ("banner.tex", "icon.tex", "pal.bin", "tex.bin"):
            require((belts / (r["id"] + "_" + suffix)).stat().st_size > 0, r["id"])
    print(f"95 wrestlers, 380 looks and portraits, {fallbacks} fallback slots, "
          f"95 themes, {videos} videos, 16 arenas, 11 titles checked.")


if __name__ == "__main__":
    check(Path(sys.argv[1]))
