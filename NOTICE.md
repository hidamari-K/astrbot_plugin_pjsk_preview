# NOTICE — 第三方组件声明

本插件包含或依赖以下第三方项目，特此声明。

---

## sekai-mmw-preview-web

**PJSK 网页 3D 谱面预览器**

- 仓库：https://github.com/watagashi-uni/sekai-mmw-preview-web
- 作者：watagashi-uni
- 作者主页：https://github.com/watagashi-uni
- 在线版：https://chartview.unipjsk.com
- 许可：GNU Affero General Public License v3.0 (AGPL-3.0)
- 完整协议：见本目录 `LICENSE`

### 使用方式

本插件通过自行编译该项目（Emscripten WASM + Vite）得到前端产物，
并完整包含以下内容：

```
tools/web/dist/
├── index.html
├── manifest.webmanifest
├── assets/                  # JS 打包产物、贴图、字体、音效
├── wasm/
│   ├── mmw-preview.wasm     # 3D 渲染与谱面播放核心（C++ 编译）
│   └── sus-to-json/         # SUS 解析器（C++ 编译）
└── pwa/
```

前端资源包 `pjsk_preview_web_assets.zip` 中另含：

```
assets/mmw/font/      字体
assets/mmw/overlay/   HUD 图层（combo / judge / score / life / bggen / AP 演出）
assets/mmw/effects/   特效贴图
```

以上全部为原项目的版权素材。

### 本插件的改动

本插件**未修改**上游的 C++ 源码逻辑，仅在其 TypeScript 入口
（`src/previewApp.ts`）加了两行导出，用于把播放器实例暴露给录制脚本：

```ts
window.__mmwPlayer = player
window.__mmwRender = () => { player.renderFrame(); return Number(player.getStateSnapshot().currentTimeSec) }
```

其余全部代码（`render_hybrid.py`、`mix_sfx.py`、`static_server.py` 等）
为本插件独立编写，不包含上游代码。

---

## 其他依赖

| 组件 | 许可 | 用途 |
| --- | --- | --- |
| AstrBot | AGPL-3.0 | 机器人框架（运行时依赖，未打包） |
| Playwright | Apache-2.0 | 浏览器自动化（运行时依赖） |
| NumPy | BSD-3-Clause | 音频采样点叠加 |
| Pillow | HPND | 图片处理 |
| FFmpeg | LGPL-2.1 / GPL-2.0 | 视频裁剪拼接混音（外部调用，未打包） |
| Microsoft Edge | 专有 | 渲染浏览器（系统自带，未打包） |

---

## AGPL-3.0 合规说明

由于本插件包含 AGPL-3.0 项目的编译产物并以网络服务形式对外提供功能，
依据 AGPL-3.0 第 13 条，本插件：

1. 以 AGPL-3.0 协议开源（见 `LICENSE`）
2. 向所有使用者提供完整源代码（即本仓库）
3. 保留上游项目的版权声明与许可信息（即本文件）

---

## 素材版权

谱面（`.sus`）、BGM、曲绘由用户自行提供，版权归各自权利人所有。

本插件仅在本地对这些文件做渲染，不上传、不分发、不存储任何官方素材。
