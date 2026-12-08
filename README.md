# PJSK 谱面预览

群里发一个 PJSK 谱面 zip，机器人渲染成一条完整的预览视频发回来。

> **渲染内核来自 [sekai-mmw-preview-web](https://github.com/watagashi-uni/sekai-mmw-preview-web)**
> —— 由 [watagashi-uni](https://github.com/watagashi-uni) 开发的 PJSK 网页 3D 谱面预览器，
> 采用 **AGPL-3.0** 协议，在线版：[chartview.unipjsk.com](https://chartview.unipjsk.com)
>
> 本插件只是把它接到 QQ 机器人上，谱面渲染、3D 演算、HUD、白光过渡、AP 演出
> 全部由原项目实现。本插件同样以 AGPL-3.0 开源。

## 效果

视频内容依次是：

1. **开场（9 秒）** —— 歌曲信息卡 + 双道白光自下而上滚动
2. **谱面** —— SUS 谱面 30fps / 1080p 全曲录制，含 HUD（SCORE / LIFE / COMBO / 判定）
3. **结尾** —— ALL PERFECT 演出

音频由三部分构成：BGM（对齐开场）+ 从播放器抓取的真实击打音效 + AP 演出音。

## 安装

本插件分**两个包**：插件本体（约 11MB，从插件市场安装）+ 前端资源包（约 30MB，网盘下载）。

### 第一步：安装插件

从 AstrBot 插件市场搜索「PJSK谱面预览」安装，或手动把本仓库放进
`AstrBot/data/plugins/astrbot_plugin_pjsk_preview/`。

### 第二步：下载前端资源包

渲染需要字体、overlay、特效等资源（约 30MB），因超出市场 16MB 限制单独分发。

下载 `pjsk_preview_web_assets.zip`，然后二选一：

**方式 A：填下载地址（推荐）**

在插件配置 `assets_url` 填入直链，首次渲染时会自动下载解压。

**方式 B：手动解压**

解压后把 `assets/` 目录合并到：

```
AstrBot/data/plugins/astrbot_plugin_pjsk_preview/tools/web/dist/assets/
```

### 第三步：安装依赖

```bash
# 在 AstrBot 的 Python 环境里
pip install playwright numpy Pillow
playwright install ffmpeg
```

还需要：

- **ffmpeg**：填在插件配置 `ffmpeg_path`，或放进 PATH
- **Microsoft Edge**：Windows 自带；其他系统填 `edge_path`

### 第四步：验证

群里发一个谱面 zip 试试。首次渲染会下载资源包（若配置了 `assets_url`），之后无需重复。

## 用法

直接把谱面文件发到群里（或私聊）：

- `.zip` —— 谱面 + BGM + 曲绘，推荐
- `.sus` —— 单文件也能渲染，但没有 BGM

机器人会先回「📥 收到谱面文件，正在渲染…」，渲染完成后发视频。

### 打包谱面

插件自带网页打包工具，在 `tools/PJSK谱面打包工具.html`，双击打开即可，
离线可用，填好曲名/作词/作曲/编曲/演唱/难度后生成 zip。

## 渲染设置

按群独立保存，发指令即可调整：

| 指令 | 范围 | 说明 |
| --- | --- | --- |
| `/noteSpeed 12` | 1~12 | 音符流速 |
| `/背景亮度 80` | 60~100 | 背景亮度 |
| `/上隐 20` | 0~100 | 上隐遮罩 |
| `/引导线 60` | 0~100 | Guide 浓度 |
| `/bgm音量 70` | 0~100 | BGM 音量 |
| `/音效音量 50` | 0~100 | 打键音效音量 |
| `/镜像 on` | 开关 | 镜像模式 |
| `/低特效 on` | 开关 | 低特效模式 |

加 `关` / `off` 恢复默认，例如 `/noteSpeed 关`。
别名也支持：`/流速`、`/亮度`、`/音符速度`。

## 配置项

在 AstrBot WebUI 插件配置里调整：

| 键 | 说明 |
| --- | --- |
| `assets_url` | 前端资源包地址（首次渲染自动下载） |
| `python_path` | 渲染用的 Python，默认同 AstrBot |
| `mmw_dir` | 渲染引擎目录，默认插件内 `tools/` |
| `preview_base` | 预览服务地址，默认 `http://127.0.0.1:3901` |
| `ffmpeg_path` | ffmpeg 路径 |
| `edge_path` | Edge 路径 |
| `render_timeout` | 渲染总超时（秒），默认 1200 |
| `idle_timeout` | 无输出超时（秒），默认 300 |

## 渲染耗时

正片是 1:1 实时录制，两分钟谱面约需两分钟；加上开场逐帧（约 20 秒）
和编码合成，完整两分钟谱面约 3 分钟出片。

机器负载高或内存不足时会明显变慢，建议渲染时关闭其它大型程序。

## 实现说明

- **前端服务**：用内置 Python 静态服务器（`tools/static_server.py`）提供，
  HTTP/1.1 + Range 支持，不依赖 node / vite
- **开场逐帧**：前 9 秒逐帧 `seek()` + CDP 截图，完整还原白光过渡
  （网页播放器在 info 阶段不主动重绘 canvas，实时捕获会丢帧）
- **音效同步**：在页面注入钩子拦截 Web Audio 的 `trigger` 调用，
  拿到播放器真实的判定事件表，按真实时间点合成音效
- **拼接**：精确裁剪 + `h264_mp4toannexb` 转 TS + concat，全程零重编码

## 致谢与许可

### 上游项目

本插件的渲染能力**完全依赖**下面这个项目，没有它就没有这个插件：

**[sekai-mmw-preview-web](https://github.com/watagashi-uni/sekai-mmw-preview-web)** —— PJSK 网页 3D 谱面预览

- 作者：watagashi-uni（https://github.com/watagashi-uni）
- 在线版：https://chartview.unipjsk.com
- 许可：**GNU AGPL-3.0**
- 技术栈：C++ / Emscripten WASM + TypeScript + WebGL

本插件用到的全部视觉与音频实现均出自该项目，包括但不限于：

| 能力 | 来源 |
| --- | --- |
| 3D 谱面渲染、音符、轨道、判定线 | 原项目 |
| HUD（SCORE / LIFE / COMBO / 判定统计） | 原项目 |
| 开场 info 卡与双道白光滚动动画 | 原项目 |
| 结尾 ALL PERFECT 演出与音效 | 原项目 |
| SUS 解析（sus-to-json WASM） | 原项目 |
| 界面、字体、贴图、音效素材 | 原项目 |
| Web Audio 播放引擎与判定事件 | 原项目 |

本插件在其中的工作是：把浏览器渲染结果录制成视频、按判定事件合成音轨、
拼接与封装，以及接入 AstrBot 的群消息流程。

### 许可

上游项目采用 **AGPL-3.0**。本插件包含其编译产物（WASM、JS、素材），
因此同样以 **AGPL-3.0** 发布，完整协议见 [LICENSE](LICENSE)。

如果你要分发、修改或二次开发，请遵守 AGPL-3.0 的要求：
保留版权声明与许可信息，向接收者提供完整源代码。

### 素材版权

谱面文件、BGM、曲绘由用户自行提供，版权归各自权利人所有，
本插件仅做本地渲染，不分发、不存储任何官方素材。

