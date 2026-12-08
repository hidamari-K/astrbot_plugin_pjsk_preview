"""把谱面资源打包成 zip（供群里发）。

用法：
    python pack.py <输出zip> <sus文件> [bgm] [曲绘] [曲名]
    python pack.py demo.zip chart/master.sus song.mp3 cover.jpg "歌曲名"
"""

import sys
import zipfile
from pathlib import Path


def main() -> None:
    if len(sys.argv) < 3:
        print("用法: python pack.py <输出zip> <sus> [bgm] [cover] [title]")
        sys.exit(1)

    out = Path(sys.argv[1])
    sus = Path(sys.argv[2])
    bgm = Path(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[3] else None
    cover = Path(sys.argv[4]) if len(sys.argv) > 4 and sys.argv[4] else None
    title = sys.argv[5] if len(sys.argv) > 5 else ""

    if not sus.exists():
        print(f"谱面文件不存在: {sus}")
        sys.exit(1)

    out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        # 谱面：保留完整文件名，若给了曲名则用作文件名
        arc_sus = f"{title or sus.stem}{sus.suffix}"
        z.write(sus, arc_sus)
        if bgm and bgm.exists():
            z.write(bgm, f"bgm{bgm.suffix}")
        if cover and cover.exists():
            z.write(cover, f"cover{cover.suffix}")

    size_kb = out.stat().st_size / 1024
    print(f"OK {out} ({size_kb:.1f} KB)")
    with zipfile.ZipFile(out) as z:
        for i in z.infolist():
            print(f"  {i.filename}  {i.file_size / 1024:.1f} KB")


if __name__ == "__main__":
    main()
