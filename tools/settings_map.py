"""页面设置调节：在渲染前把 /noteSpeed、/背景亮度 这类参数写进页面。

每个设置对应页面上的一个控件 id + 事件类型。
"""

from __future__ import annotations

from typing import Any

# name -> (selector, kind, min, max, event)
SETTINGS: dict[str, dict[str, Any]] = {
    "notespeed": {
        "sel": "#note-speed-output",
        "kind": "notespeed",
        "min": 1.0,
        "max": 12.0,
    },
    "背景亮度": {
        "sel": "#background-brightness-input",
        "kind": "range",
        "min": 60,
        "max": 100,
    },
    "brightness": {
        "sel": "#background-brightness-input",
        "kind": "range",
        "min": 60,
        "max": 100,
    },
    "guide": {
        "sel": "#guide-alpha-input",
        "kind": "range",
        "min": 0,
        "max": 100,
    },
    "guidealpha": {
        "sel": "#guide-alpha-input",
        "kind": "range",
        "min": 0,
        "max": 100,
    },
    "bgm音量": {
        "sel": "#bgm-volume-input",
        "kind": "range",
        "min": 0,
        "max": 100,
    },
    "bgmvolume": {
        "sel": "#bgm-volume-input",
        "kind": "range",
        "min": 0,
        "max": 100,
    },
    "音效音量": {
        "sel": "#sound-volume-input",
        "kind": "range",
        "min": 0,
        "max": 100,
    },
    "soundvolume": {
        "sel": "#sound-volume-input",
        "kind": "range",
        "min": 0,
        "max": 100,
    },
    "上隐": {
        "sel": "#stage-cover-input",
        "kind": "range",
        "min": 0,
        "max": 100,
    },
    "cover": {
        "sel": "#stage-cover-input",
        "kind": "range",
        "min": 0,
        "max": 100,
    },
    "速度": {
        "sel": "#speed-select",
        "kind": "select",
    },
    "mirror": {"sel": "#mirror-input", "kind": "check"},
    "低特效": {"sel": "#low-effects-input", "kind": "check"},
    "双押线": {"sel": "#simultaneous-line-input", "kind": "check"},
}

# 中文别名
ALIASES = {
    "音符速度": "notespeed",
    "流速": "notespeed",
    "亮度": "brightness",
    "引导线": "guide",
    "音效": "soundvolume",
    "音乐音量": "bgmvolume",
    "镜像": "mirror",
    "特效": "低特效",
}


def resolve(name: str) -> str | None:
    key = name.strip().lower().replace(" ", "")
    if key in SETTINGS:
        return key
    return ALIASES.get(key)


async def apply_settings(page, settings: dict[str, str]) -> list[str]:
    """把设置写入页面控件，返回已应用的 "名=值" 列表。"""
    applied: list[str] = []
    for raw_name, raw_value in settings.items():
        key = resolve(raw_name)
        if not key:
            continue
        spec = SETTINGS[key]
        sel = spec["sel"]
        kind = spec["kind"]
        try:
            exists = await page.evaluate(
                "(s) => !!document.querySelector(s)", sel
            )
            if not exists:
                continue

            if kind == "notespeed":
                val = max(spec["min"], min(spec["max"], float(raw_value)))
                await page.evaluate(
                    """(arg) => {
                        const out = document.querySelector(arg.sel);
                        if (!out) return;
                        // 通过 +/- 按钮逐步调整到目标值
                        const cur = parseFloat(out.textContent || '0') || 0;
                        const target = arg.val;
                        const step1 = document.querySelector('#note-speed-plus-one-button');
                        const stepDot1 = document.querySelector('#note-speed-plus-point-one-button');
                        const minus1 = document.querySelector('#note-speed-minus-one-button');
                        const minusDot1 = document.querySelector('#note-speed-minus-point-one-button');
                        const click = (el) => el && el.click();
                        let diff = target - cur;
                        // 粗调
                        while (Math.abs(diff) >= 1) {
                            click(diff > 0 ? step1 : minus1);
                            diff += diff > 0 ? -1 : 1;
                        }
                        // 细调
                        let guard = 0;
                        while (Math.abs(diff) > 0.05 && guard++ < 20) {
                            click(diff > 0 ? stepDot1 : minusDot1);
                            diff += diff > 0 ? -0.1 : 0.1;
                        }
                    }""",
                    {"sel": sel, "val": val},
                )
                applied.append(f"{raw_name}={val}")

            elif kind == "range":
                val = max(spec["min"], min(spec["max"], float(raw_value)))
                await page.evaluate(
                    """(arg) => {
                        const el = document.querySelector(arg.sel);
                        if (!el) return;
                        el.value = String(arg.val);
                        el.dispatchEvent(new Event('input', { bubbles: true }));
                        el.dispatchEvent(new Event('change', { bubbles: true }));
                    }""",
                    {"sel": sel, "val": val},
                )
                applied.append(f"{raw_name}={val}")

            elif kind == "check":
                want = str(raw_value).lower() not in ("0", "false", "off", "否")
                checked = await page.evaluate(
                    "(s) => document.querySelector(s).checked", sel
                )
                if checked != want:
                    await page.click(sel, timeout=3000)
                applied.append(f"{raw_name}={want}")

            elif kind == "select":
                await page.select_option(sel, str(raw_value))
                applied.append(f"{raw_name}={raw_value}")

        except Exception:  # noqa: BLE001
            continue

    if applied:
        await page.wait_for_timeout(300)
    return applied
