#!/usr/bin/env python3
"""扫描 assets/ 生成 guitar.json 并组装 dist/。

文件名约定：`<歌名>吉他谱_<歌手>_<调式>...pdf`，或 `<曲名>-<序号>.jpg`。
解析不出来的按原名入库，不丢条目。
"""
from __future__ import annotations

import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
DIST = ROOT / "dist"
STATIC = ["index.html", "app.js", "style.css"]
EXTS = {".pdf", ".jpg", ".jpeg", ".png", ".webp", ".gif"}

KEY_RE = re.compile(r"[ABCDEFG][升降#b]?\s*调", re.I)
IMG_SEQ = re.compile(r"-\d+$")


def parse(stem: str) -> dict:
    """从文件名里拆出 曲名 / 歌手 / 调式。"""
    s = stem.replace("吉他谱", " ").replace("指弹谱", " ").replace("弹唱谱", " ")
    s = re.sub(r"[-_](谱全了|谱全|吉他谱网.*)$", "", s)
    parts = [p.strip() for p in re.split(r"[_\-]", s) if p.strip()]
    # 图片类（如 way-back-home-1）不拆歌手，整名作标题
    if IMG_SEQ.search(stem) and "吉他谱" not in stem:
        return {"title": stem, "artist": "", "key": ""}
    title = parts[0] if parts else stem
    artist = parts[1] if len(parts) > 1 else ""
    if artist.isdigit():            # 文件名里的 -1 / -2 分页后缀
        title, artist = f"{title} {artist}", ""
    m = KEY_RE.search(s)
    key = m.group(0) if m else ""
    return {"title": title, "artist": artist, "key": key}


def build_manifest() -> list[dict]:
    items = []
    for p in sorted(ASSETS.rglob("*")):
        if not p.is_file() or p.suffix.lower() not in EXTS:
            continue
        rel = p.relative_to(ROOT).as_posix()
        meta = parse(p.stem)
        tags = [t for t in (meta["title"], meta["artist"], meta["key"], p.stem) if t]
        items.append(
            {
                "name": p.stem,
                "title": meta["title"],
                "artist": meta["artist"],
                "key": meta["key"],
                "file": rel,
                "ext": p.suffix.lower().lstrip("."),
                "kind": "pdf" if p.suffix.lower() == ".pdf" else "image",
                "size": p.stat().st_size,
                "tags": tags,
            }
        )
    return items


def main() -> int:
    items = build_manifest()
    (ROOT / "guitar.json").write_text(
        json.dumps({"count": len(items), "items": items}, ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8",
    )
    print(f"guitar.json: {len(items)} 条")

    if "--manifest-only" in sys.argv:
        return 0

    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir(parents=True)
    for name in STATIC:
        if (ROOT / name).exists():
            shutil.copy2(ROOT / name, DIST / name)
    shutil.copy2(ROOT / "guitar.json", DIST / "guitar.json")
    shutil.copytree(ASSETS, DIST / "assets")
    (DIST / ".nojekyll").write_text("")
    total = sum(f.stat().st_size for f in DIST.rglob("*") if f.is_file())
    print(f"dist/: {total / 1048576:.1f} MB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
