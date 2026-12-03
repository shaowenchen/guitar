# guitar

## 本地预览

```bash
python3 scripts/build.py      # 生成 guitar.json 与 dist/
python3 -m http.server -d dist 8000
```

## 新增曲谱

把 PDF 或图片放进 `assets/`，文件名建议 `<歌名>吉他谱_<歌手>_<调式>.pdf`（构建时自动拆出曲名/歌手/调式），然后跑 `python3 scripts/build.py` 并推 `dev`。
