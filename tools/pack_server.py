"""PJSK 谱面打包工具 —— 浏览器里填完整信息，生成可直接发群的 zip。

启动： python pack_server.py
打开： http://127.0.0.1:3902
"""

import io
import json
import zipfile
from pathlib import Path

from flask import Flask, render_template_string, request, send_file

app = Flask(__name__)

PAGE = """
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>PJSK 谱面打包工具</title>
<style>
  * { box-sizing: border-box; }
  body {
    margin: 0; padding: 30px 20px;
    font-family: -apple-system, "Microsoft YaHei", sans-serif;
    background: #0f172a; color: #e2e8f0;
  }
  .wrap { max-width: 760px; margin: 0 auto; }
  h1 { font-size: 21px; margin: 0 0 5px; }
  .sub { color: #94a3b8; font-size: 13px; margin-bottom: 22px; }
  .card {
    background: #1e293b; border: 1px solid #334155; border-radius: 12px;
    padding: 20px; margin-bottom: 14px;
  }
  .card h2 {
    font-size: 13px; color: #818cf8; margin: 0 0 14px;
    font-weight: 600; letter-spacing: .5px;
  }
  .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
  .full { grid-column: 1 / -1; }
  label { display: block; font-size: 12px; color: #94a3b8; margin-bottom: 5px; }
  input[type=text], input[type=file], select {
    width: 100%; padding: 8px 10px; border-radius: 7px;
    border: 1px solid #475569; background: #0f172a; color: #e2e8f0;
    font-size: 13px; font-family: inherit;
  }
  input[type=file] { padding: 6px; }
  select { cursor: pointer; }
  .req { color: #f87171; }
  .hint { font-size: 11px; color: #64748b; margin-top: 4px; }
  button {
    width: 100%; padding: 13px; border: 0; border-radius: 9px;
    background: #6366f1; color: #fff; font-size: 15px; font-weight: 600;
    cursor: pointer; margin-top: 4px;
  }
  button:hover { background: #4f46e5; }
  button:disabled { background: #475569; cursor: not-allowed; }
  .msg { font-size: 13px; margin-top: 12px; min-height: 18px; }
</style>
</head>
<body>
<div class="wrap">
  <h1>PJSK 谱面打包工具</h1>
  <div class="sub">填好信息生成 zip，发到群里自动渲染预览视频</div>

  <div class="card">
    <h2>文件</h2>
    <div class="grid">
      <div class="full">
        <label>谱面文件 <span class="req">*</span>（.sus / 谱面 .json）</label>
        <input type="file" id="sus" accept=".sus,.json">
      </div>
      <div>
        <label>BGM（可选）</label>
        <input type="file" id="bgm" accept="audio/*,.mp3,.ogg,.wav,.m4a,.aac,.flac">
      </div>
      <div>
        <label>曲绘（可选）</label>
        <input type="file" id="cover" accept="image/*">
      </div>
    </div>
  </div>

  <div class="card">
    <h2>歌曲信息（开场 info 显示）</h2>
    <div class="grid">
      <div class="full">
        <label>曲名</label>
        <input type="text" id="title" placeholder="例如：Tell Your World">
      </div>
      <div>
        <label>作词</label>
        <input type="text" id="lyricist" placeholder="例如：kz">
      </div>
      <div>
        <label>作曲</label>
        <input type="text" id="composer" placeholder="例如：kz">
      </div>
      <div>
        <label>编曲</label>
        <input type="text" id="arranger" placeholder="例如：kz">
      </div>
      <div>
        <label>演唱</label>
        <input type="text" id="vocal" placeholder="例如：初音ミク">
      </div>
      <div>
        <label>难度</label>
        <select id="difficulty">
          <option value="">（不指定）</option>
          <option value="EASY">EASY</option>
          <option value="NORMAL">NORMAL</option>
          <option value="HARD">HARD</option>
          <option value="EXPERT">EXPERT</option>
          <option value="MASTER" selected>MASTER</option>
          <option value="APPEND">APPEND</option>
          <option value="ETERNAL">ETERNAL</option>
        </select>
      </div>
      <div>
        <label>offset（毫秒，可选）</label>
        <input type="text" id="offset" placeholder="例如 9000">
      </div>
    </div>
  </div>

  <div class="card">
    <h2>自制谱信息（可选，不填则不显示图标）</h2>
    <div class="grid">
      <div>
        <label>谱面标题</label>
        <input type="text" id="scoreTitle" placeholder="默认使用曲名">
      </div>
      <div>
        <label>谱面作者</label>
        <input type="text" id="scoreCreator" placeholder="例如：某某">
      </div>
    </div>
    <div class="hint">留空则开场不显示自制谱图标与谱面信息</div>
  </div>

  <button id="go">生成 zip 并下载</button>
  <div class="msg" id="msg"></div>
</div>

<script src="https://cdn.jsdelivr.net/npm/jszip@3.10.1/dist/jszip.min.js"></script>
<script>
const $ = (id) => document.getElementById(id);
const val = (id) => ($(id).value || '').trim();
const msg = $('msg');

$('go').addEventListener('click', async () => {
  const susFile = $('sus').files[0];
  if (!susFile) {
    msg.textContent = '请先选择谱面文件';
    msg.style.color = '#f87171';
    return;
  }

  msg.textContent = '正在打包...';
  msg.style.color = '#94a3b8';
  $('go').disabled = true;

  try {
    const zip = new JSZip();

    // 谱面文件（用曲名命名，方便插件识别）
    const stem = susFile.name.replace(/\.[^.]+$/, '');
    const ext = susFile.name.slice(stem.length);
    zip.file((val('title') || stem) + ext, susFile);

    // BGM / 曲绘
    const bgmFile = $('bgm').files[0];
    if (bgmFile) {
      const e = bgmFile.name.match(/\.[^.]+$/);
      zip.file('bgm' + (e ? e[0] : ''), bgmFile);
    }
    const coverFile = $('cover').files[0];
    if (coverFile) {
      const e = coverFile.name.match(/\.[^.]+$/);
      zip.file('cover' + (e ? e[0] : ''), coverFile);
    }

    // 元数据（插件读取 meta.json）
    const meta = {};
    for (const k of ['title','lyricist','composer','arranger','vocal',
                     'difficulty','offset','scoreTitle','scoreCreator']) {
      const v = val(k);
      if (v) meta[k] = v;
    }
    if (Object.keys(meta).length) {
      zip.file('meta.json', JSON.stringify(meta, null, 2));
    }

    const blob = await zip.generateAsync({ type: 'blob', compression: 'DEFLATE' });
    const name = (val('title') || stem) + '.zip';
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = name;
    a.click();
    URL.revokeObjectURL(a.href);

    const fields = Object.keys(meta).length;
    msg.textContent = '已生成 ' + name + '（' + (blob.size/1024).toFixed(1)
      + ' KB，含 ' + fields + ' 项信息），发到群里即可';
    msg.style.color = '#34d399';
  } catch (e) {
    msg.textContent = '打包失败：' + e.message;
    msg.style.color = '#f87171';
  } finally {
    $('go').disabled = false;
  }
});
</script>
</body>
</html>
"""


@app.route("/")
def index():
    return render_template_string(PAGE)


@app.route("/pack", methods=["POST"])
def pack():
    sus = request.files.get("sus")
    if not sus:
        return {"ok": False, "error": "缺少谱面文件"}, 400
    meta = {}
    for k in ("title", "lyricist", "composer", "arranger", "vocal",
              "difficulty", "offset", "scoreTitle", "scoreCreator"):
        v = (request.form.get(k) or "").strip()
        if v:
            meta[k] = v
    title = meta.get("title") or Path(sus.filename or "chart").stem
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(f"{title}{Path(sus.filename or '.sus').suffix}", sus.read())
        for field in ("bgm", "cover"):
            f = request.files.get(field)
            if f:
                z.writestr(f"{field}{Path(f.filename or '').suffix}", f.read())
        if meta:
            z.writestr("meta.json", json.dumps(meta, ensure_ascii=False, indent=2))
    buf.seek(0)
    return send_file(buf, mimetype="application/zip", as_attachment=True,
                     download_name=f"{title}.zip")


if __name__ == "__main__":
    print("打包工具: http://127.0.0.1:3902")
    app.run(host="127.0.0.1", port=3902, debug=False)
