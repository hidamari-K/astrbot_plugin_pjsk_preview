"""SUS 音符时间解析（正确版）。

SUS 格式：
  #mmmpp: data
    mmm = 小节号（3位，从 000 开始）
    pp  = 小节内的拍位置（2位，00~15，4/4 拍共 16 个 1/4 位）
    data = 该位置起一个拍内的音符序列，每字符占 1/len(data) 拍

  小节长度 = 4 拍（部分谱面用 #xxx02: N 指定每小节拍数）
  tick 时间 = (mmm * beats_per_measure + pp/4 + i/len) * 60 / bpm
"""

from __future__ import annotations

import re
from pathlib import Path


def parse_sus_notes(sus_text: str) -> dict:
    bpm_defs = {k: float(v) for k, v in re.findall(r"#BPM([0-9A-Za-z]+):\s*([\d.]+)", sus_text)}
    if not bpm_defs:
        bpm_defs = {"01": 120.0}

    # 小节拍数覆盖：#xxx02: N
    measure_beats = {}
    for m in re.finditer(r"^#(\d{3})02:\s*(\d+)\s*$", sus_text, re.M):
        measure_beats[int(m.group(1))] = int(m.group(2))

    # BPM 变更：#xxx08: BPMID
    bpm_at = {}   # (measure, pp) -> bpm
    for m in re.finditer(r"^#(\d{3})(\d{2}):\s*([0-9A-Za-z]+)\s*$", sus_text, re.M):
        measure, pos, data = int(m.group(1)), int(m.group(2)), m.group(3)
        if data.isdigit() and len(data) <= 2 and data in bpm_defs:
            bpm_at[(measure, pos)] = bpm_defs[data]
        elif data.startswith("BPM"):
            pass

    # 收集音符行
    note_rows = []
    for m in re.finditer(r"^#(\d{3})(\d{2}):\s*([0-9A-Za-z]+)\s*$", sus_text, re.M):
        measure, pos, data = int(m.group(1)), int(m.group(2)), m.group(3)
        if data.isdigit() and len(data) <= 2:
            continue  # BPM 行
        if not any(c in "123456789" for c in data):
            continue
        note_rows.append((measure, pos, data))

    # 逐小节累加时间（用当前生效 BPM）
    cur_bpm = bpm_defs.get("01") or list(bpm_defs.values())[0]
    measure_start = {}   # measure -> 起始秒
    t = 0.0
    max_measure = max((r[0] for r in note_rows), default=0)
    for m_idx in range(0, max_measure + 2):
        measure_start[m_idx] = t
        beats = measure_beats.get(m_idx, 4)
        # 该小节内若有 BPM 变更，取第一个
        for (bm, bp), bv in sorted(bpm_at.items()):
            if bm == m_idx and bp == 0:
                cur_bpm = bv
        t += beats * (60.0 / cur_bpm)

    notes = []
    for measure, pos, data in note_rows:
        base = measure_start.get(measure, 0.0)
        beats = measure_beats.get(measure, 4)
        beat_sec = 60.0 / cur_bpm
        n = len(data)
        # pp 表示小节内第几个 1/4 拍位置（0 ~ beats*4）
        frac_beat = pos / 4.0
        for i, ch in enumerate(data):
            if ch in "123456789":
                sub = i / n            # 该行覆盖 1 拍
                note_t = base + (frac_beat + sub) * beat_sec
                notes.append({
                    "measure": measure, "pos": pos, "idx": i,
                    "type": ch, "time": round(note_t, 4),
                })

    notes.sort(key=lambda x: x["time"])
    return {
        "bpm": cur_bpm,
        "count": len(notes),
        "notes": notes,
        "first": notes[0] if notes else None,
        "last": notes[-1] if notes else None,
        "waveoffset": (lambda m: float(m.group(1)) if m else None)(
            re.search(r"#WAVEOFFSET\s+(-?[\d.]+)", sus_text)
        ),
    }


if __name__ == "__main__":
    p = Path(r"D:\下载\1234\2021\master.sus")
    info = parse_sus_notes(p.read_text(encoding="utf-8", errors="replace"))
    print(f"bpm={info['bpm']} notes={info['count']} waveoffset={info['waveoffset']}")
    print("first:", info["first"])
    print("last:", info["last"])
