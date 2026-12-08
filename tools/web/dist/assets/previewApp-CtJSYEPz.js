import{_ as Rt}from"./index-CnWza6E8.js";const qt="mmw-preview.9c7cccbeeb53.wasm";function ye(e){const t=typeof e=="string"?e:e instanceof Error?e.stack||e.message:String(e),o=window.__MMW_DEBUG_ERRORS__??=[];o.push(t),o.length>60&&o.splice(0,o.length-60),console.error("[MMW]",t)}let ve=null;async function $t(){return ve||(ve=Rt(()=>import("./mmw-preview-D5pua_N6.js"),[]).then(async e=>e.default({locateFile:t=>t.endsWith(".wasm")?`/wasm/${qt}`:`/wasm/${t}`,print:(...t)=>{t.length>0&&ye(t.map(o=>String(o)).join(" "))},printErr:(...t)=>{t.length>0&&ye(t.map(o=>String(o)).join(" "))},onAbort:t=>{ye(`wasm abort: ${String(t)}`)}}))),ve}function Ut(e){switch(e){case 1:return"loading";case 2:return"ready";case 3:return"playing";case 4:return"paused";case 5:return"error";default:return"idle"}}class Vt{module=null;canvasSelector="#preview-canvas";async init(t,o,n,s){if(t.id||(t.id="preview-canvas"),this.canvasSelector=`#${t.id}`,this.module||(this.module=await $t()),Number(this.module.ccall("initPlayer","number",["string","number","number","number"],[this.canvasSelector,Math.max(1,Math.round(o)),Math.max(1,Math.round(n)),Math.max(.1,s)]))!==1)throw new Error(this.getWarningText()||"Failed to initialize wasm player.")}async preloadAsset(t,o){this.assertReady(),await this.callWithBytes("preloadAssetData",t,o)}async preloadFont(t,o){this.assertReady(),await this.callWithBytes("preloadFontData",t,o)}async preloadSound(t,o){this.assertReady(),await this.callWithBytes("preloadSoundData",t,o,!0)}async loadSession(t){this.assertReady();const o=this.allocString(t.scoreText),n=this.allocString(t.metadata.title??""),s=this.allocString(t.metadata.lyricist??""),i=this.allocString(t.metadata.composer??""),u=this.allocString(t.metadata.arranger??""),l=this.allocString(t.metadata.vocal??""),h=this.allocString(t.metadata.difficulty??""),p=this.allocString(t.metadata.scoreTitle??""),w=this.allocString(t.metadata.scoreCreator??""),m=this.allocBytes(t.bgmBytes),b=this.allocBytes(t.coverBytes);try{const V=t.scoreFormat==="custom-score-json"?"loadCustomScoreJsonSession":"loadSession",J=await this.call(V,"number",["number","number","number","number","number","number","number","number","number","number","number","number","number","number","number","number"],[o,t.sourceOffsetMs,t.effectiveLeadInMs,m.ptr,m.length,b.ptr,b.length,n,s,i,u,l,h,t.metadata.customScoreInfo?1:0,p,w],!0);if(Number(J)!==1)throw new Error(this.getWarningText()||"Failed to load preview session.")}finally{this.freePtr(o),this.freePtr(n),this.freePtr(s),this.freePtr(i),this.freePtr(u),this.freePtr(l),this.freePtr(h),this.freePtr(p),this.freePtr(w),this.freePtr(m.ptr),this.freePtr(b.ptr)}}async play(){const t=await this.call("playPlayer","number",[],[],!0);return Number(t)===1}async unlockAudio(){const t=await this.call("unlockPlayerAudio","number",[],[],!0);return Number(t)===1}pause(){this.assertReady().ccall("pausePlayer",null,[],[])}seek(t){this.assertReady().ccall("seekPlayer",null,["number"],[t])}setPlaybackRate(t){this.assertReady().ccall("setPlayerPlaybackRate",null,["number"],[t])}setAudioVolumes(t,o){this.assertReady().ccall("setPlayerAudioVolumes",null,["number","number"],[t,o])}resize(t,o,n){this.assertReady().ccall("resizePlayer",null,["number","number","number"],[Math.max(1,Math.round(t)),Math.max(1,Math.round(o)),Math.max(.1,n)])}setPreviewConfig(t){this.assertReady().ccall("setPlayerPreviewConfig",null,["number","number","number","number","number","number","number","number","number","number","number","number","number"],[t.mirror?1:0,t.flickAnimation?1:0,t.holdAnimation?1:0,t.simultaneousLine?1:0,t.effectProfile,t.noteSkin,t.noteSpeed,t.holdAlpha,t.guideAlpha,t.stageCover,t.stageOpacity,t.backgroundBrightness,t.effectOpacity])}renderFrame(){this.assertReady().ccall("renderPlayerFrame",null,[],[])}getStateSnapshot(){const t=this.assertReady(),o=String(t.ccall("getPlayerWarningText","string",[],[]));return{currentTimeSec:Number(t.ccall("getPlayerCurrentTimeSec","number",[],[])),durationSec:Number(t.ccall("getPlayerDurationSec","number",[],[])),chartEndSec:Number(t.ccall("getPlayerChartEndSec","number",[],[])),sourceOffsetSec:Number(t.ccall("getPlayerSourceOffsetSec","number",[],[])),effectiveLeadInSec:Number(t.ccall("getPlayerEffectiveLeadInSec","number",[],[])),audioStartDelaySec:Number(t.ccall("getPlayerAudioStartDelaySec","number",[],[])),apStartSec:Number(t.ccall("getPlayerApStartSec","number",[],[])),transportState:Ut(Number(t.ccall("getPlayerTransportState","number",[],[]))),requiresGesture:Number(t.ccall("getPlayerRequiresGesture","number",[],[]))===1,hasAudio:Number(t.ccall("getPlayerHasAudio","number",[],[]))===1,warnings:o.trim()}}dispose(){this.module&&this.module.ccall("disposePlayer",null,[],[])}getWarningText(){return this.module?String(this.module.ccall("getPlayerWarningText","string",[],[])||""):""}async callWithBytes(t,o,n,s=!1){const i=this.allocString(o),u=this.allocBytes(n);try{const l=await this.call(t,"number",["number","number","number"],[i,u.ptr,u.length],s);if(Number(l)!==1)throw new Error(this.getWarningText()||`Failed to call ${t}.`)}finally{this.freePtr(i),this.freePtr(u.ptr)}}async call(t,o,n,s,i=!1){const l=this.assertReady().ccall(t,o,n,s,i?{async:!0}:void 0);return i?await l:l}allocString(t){const o=this.assertReady(),n=new TextEncoder().encode(t),s=o._malloc(n.length+1);return o.HEAPU8.set(n,s),o.HEAPU8[s+n.length]=0,s}allocBytes(t){const o=this.assertReady();if(!t||t.length===0)return{ptr:0,length:0};const n=o._malloc(t.length);return o.HEAPU8.set(t,n),{ptr:n,length:t.length}}freePtr(t){!this.module||!t||this.module._free(t)}assertReady(){if(!this.module)throw new Error("Wasm module has not been initialized.");return this.module}}let be=null;function qe(e){const o="/".endsWith("/")?"/":"//";return new URL(`${o}${e.replace(/^\/+/,"")}`,window.location.href).toString()}async function Ht(){return be||(be=import(qe("wasm/sus-to-json/sus_to_json_wasm.js")).then(t=>t.default({locateFile:o=>qe(`wasm/sus-to-json/${o}`)}))),be}function Dt(e){if(e.startsWith('{"error":'))try{const t=JSON.parse(e);if(typeof t.error=="string"&&t.error)throw new Error(`SUS 转 JSON 失败：${t.error}`)}catch(t){throw t instanceof Error&&t.message.startsWith("SUS 转 JSON 失败：")?t:new Error(`SUS 转 JSON 失败：${e}`)}}async function Wt(e,t=!1){const o=await Ht(),n=o.stringToNewUTF8(e);let s=0;try{if(s=o._sus_to_json(n,t?1:0),!s)throw new Error("SUS 转 JSON 失败：wasm 没有返回结果");const i=o.UTF8ToString(s);return Dt(i),i}finally{s&&o._sus_free(s),o._free(n)}}function S(e,t){for(const o of t){const n=e.searchParams.get(o);if(n!==null&&n.trim()!=="")return n}return null}function $e(e){return e&&typeof e=="object"&&!Array.isArray(e)?e:null}function Ue(e){if(typeof e=="boolean")return e;if(typeof e=="number")return e!==0;if(typeof e=="string"){const t=e.trim().toLowerCase();if(["1","true","yes","on"].includes(t))return!0;if(["0","false","no","off"].includes(t))return!1}return null}function jt(e){const t=typeof e=="string"?e:typeof e=="number"&&Number.isFinite(e)||typeof e=="bigint"?String(e):null;if(t===null)return null;const o=t.trim();return o===""?null:o}function y(e,t){for(const o of t){const n=jt(e[o]);if(n!==null)return n}return null}function Ve(e){const t=e.replace(/-/g,"+").replace(/_/g,"/"),o=t+"=".repeat((4-(t.length%4||4))%4);if(typeof atob=="function"){const n=atob(o),s=Uint8Array.from(n,i=>i.charCodeAt(0));return new TextDecoder("utf-8").decode(s)}throw new Error("Base64 decoder unavailable.")}function Gt(e){const t=S(e,["config","cfg"]);if(!t)return null;const o=[t];try{o.push(decodeURIComponent(t))}catch{}try{o.push(Ve(t))}catch{}try{o.push(decodeURIComponent(Ve(t)))}catch{}for(const n of o)try{const s=JSON.parse(n);if(s&&typeof s=="object"&&!Array.isArray(s))return s}catch{}throw new Error("Invalid `config` query parameter.")}function Jt(e){const t=Gt(e),o=t?$e(t.info)??$e(t.i):null,n=(t?y(t,["s","sus"]):null)??e.searchParams.get("sus"),s=(t?y(t,["j","json","customScoreJson","scoreJson"]):null)??S(e,["json","customScoreJson","scoreJson"]);if(!n&&!s)throw new Error("Missing required `sus`/`json` query parameter.");const i=(t?y(t,["o","offset"]):null)??e.searchParams.get("offset"),u=i===null||i.trim()===""?null:Number.parseFloat(i.trim());if(u!==null&&Number.isNaN(u))throw new Error("Invalid `offset` query parameter.");const l=(o?y(o,["title","scoreTitle","name"]):null)??(t?y(t,["st","scoreTitle","chartTitle"]):null)??S(e,["scoreTitle","chartTitle"]),h=(o?y(o,["creator","author","userName","scoreCreator"]):null)??(t?y(t,["sc","scoreCreator","chartCreator","author"]):null)??S(e,["scoreCreator","chartCreator","author"]);return{sus:n??"",customScoreJson:s,bgm:(t?y(t,["b","bgm"]):null)??e.searchParams.get("bgm"),cover:(t?y(t,["c","cover"]):null)??e.searchParams.get("cover"),rawOffsetMs:u,title:(t?y(t,["t","title","songTitle","musicTitle"]):null)??S(e,["title","songTitle","musicTitle"]),lyricist:(t?y(t,["ly","lyricist","lyrics","lyric","songwriter"]):null)??S(e,["lyricist","lyrics","lyric","songwriter"]),composer:(t?y(t,["co","composer","music"]):null)??S(e,["composer","music"]),arranger:(t?y(t,["ar","arranger","arrangement","arrange"]):null)??S(e,["arranger","arrangement","arrange"]),vocal:(t?y(t,["v","vocal","vocals","vo","singer"]):null)??S(e,["vocal","vocals","vo","singer"]),difficulty:(t?y(t,["d","difficulty","diff","level"]):null)??S(e,["difficulty","diff","level"]),customScoreInfo:(t?Ue(t.customScoreInfo??t.customInfo??t.ci):null)??Ue(S(e,["customScoreInfo","customInfo","ci"]))??(o!==null||l!==null||h!==null),scoreTitle:l,scoreCreator:h,description1:(t?y(t,["d1","description1","desc1","introDesc1","meta1","info1"]):null)??S(e,["description1","desc1","introDesc1","meta1","info1"]),description2:(t?y(t,["d2","description2","desc2","introDesc2","meta2","info2"]):null)??S(e,["description2","desc2","introDesc2","meta2","info2"]),extra:(t?y(t,["e","extra","subtitle","tag","introExtra"]):null)??S(e,["extra","subtitle","tag","introExtra"])}}function zt(e){const t=e.match(/^#WAVEOFFSET\s+([+-]?\d+(?:\.\d+)?)/im);if(!t)return 0;const o=Number.parseFloat(t[1]);return Number.isFinite(o)?o*1e3:0}function Kt(e,t){return e!==null?-e:zt(t)}const M={mirror:!1,flickAnimation:!0,holdAnimation:!0,simultaneousLine:!0,effectProfile:0,noteSkin:0,noteSpeed:10.5,holdAlpha:.74,guideAlpha:.5,stageCover:0,stageOpacity:1,backgroundBrightness:1,effectOpacity:1,bgmVolume:1,soundVolume:1},Yt=9e3,X=3e4,nt="preview-runtime-config",rt="preview-low-resolution",st="preview-font-hint-seen",Xt=1920,Qt=1080,Zt=1280,eo=720,to=50,oo=3e3,no="mmw-static-runtime-v2",ro={perfect:"/assets/mmw/sound/se_live_perfect.mp3",criticalTap:"/assets/mmw/sound/se_live_critical.mp3",flick:"/assets/mmw/sound/se_live_flick.mp3",flickCritical:"/assets/mmw/sound/se_live_flick_critical.mp3",trace:"/assets/mmw/sound/se_live_trace.mp3",traceCritical:"/assets/mmw/sound/se_live_trace_critical.mp3",tick:"/assets/mmw/sound/se_live_connect.mp3",tickCritical:"/assets/mmw/sound/se_live_connect_critical.mp3",holdLoop:"/assets/mmw/sound/se_live_long.mp3",holdLoopCritical:"/assets/mmw/sound/se_live_long_critical.mp3",allPerfect:"/assets/mmw/overlay/ap-native/all-perfect.m4a"},at=document.querySelector("#app");if(!at)throw new Error("Missing app root.");const r=at;r.innerHTML=`
  <div class="app-layout">
    <aside class="app-sidebar">
      <div class="sidebar-header">
        <div class="sidebar-brand">PJSK谱面在线预览</div>
        <button class="mobile-menu-toggle" id="mobile-menu-toggle" aria-label="Toggle Menu">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <line x1="3" y1="12" x2="21" y2="12"></line>
            <line x1="3" y1="6" x2="21" y2="6"></line>
            <line x1="3" y1="18" x2="21" y2="18"></line>
          </svg>
        </button>
      </div>
      <nav class="sidebar-nav" id="sidebar-nav">
        <a href="/" class="nav-link">主页</a>
        <a href="/upload" class="nav-link">加载自制谱</a>
        <a href="/preview" class="nav-link is-active">预览页</a>
        <a href="/about" class="nav-link">关于</a>
        <a href="https://viewer.unipjsk.com/musics" target="_blank" rel="noreferrer" class="nav-link">官服歌曲</a>
      </nav>
    </aside>
    <main class="app-main">
      <div class="app-shell" id="app-shell">
        <section class="preview-panel" id="preview-panel">
          <canvas class="preview-canvas" id="preview-canvas"></canvas>
          <button class="exit-fullscreen-button" id="exit-fullscreen-button" type="button" hidden title="退出全屏" aria-label="退出全屏"></button>
          <button class="lock-controls-button" id="lock-controls-button" type="button" hidden title="锁定控制栏" aria-label="锁定控制栏"></button>
          <div class="status-layer" id="status-layer">
            <div class="status-card">
              <div class="status-title" id="status-title">正在初始化预览</div>
              <div class="status-text" id="status-text">加载 wasm 模块和原生 Overlay 资源中…</div>
              <div class="status-progress" id="status-progress" hidden>
                <div class="status-progress-track">
                  <div class="status-progress-fill" id="status-progress-fill"></div>
                </div>
                <div class="status-progress-label" id="status-progress-label"></div>
              </div>
            </div>
          </div>
          <div class="unlock-layer" id="unlock-layer" hidden>
            <div class="unlock-card">
              <div class="status-title">浏览器需要一次点击来启动音频</div>
              <div class="status-text">点击后会继续当前播放请求，BGM 与 key 音会按同一时间轴同步。</div>
              <button class="unlock-button" id="unlock-button" type="button">启动音频</button>
            </div>
          </div>
          <div class="bgm-loading-layer" id="bgm-loading-layer" hidden>
            <div class="status-card">
              <div class="status-title">正在加载歌曲</div>
              <div class="status-text">BGM 还在解码，请稍候。</div>
            </div>
          </div>
        </section>
        <section class="controls">
          <div class="controls-row controls-row-main">
            <button id="play-toggle" type="button" class="has-icon"></button>
            <div class="time-readout" id="time-readout">00:00 / 00:00</div>
          </div>
          <div class="controls-row controls-row-progress">
            <input id="progress-input" class="timeline" type="range" min="0" max="0" step="0.001" value="0" />
          </div>
          <div class="controls-row controls-row-speed">
            <label>
              速度
              <select id="speed-select">
                <option value="0.25">0.25x</option>
                <option value="0.5">0.5x</option>
                <option value="0.75">0.75x</option>
                <option value="1" selected>1x</option>
                <option value="1.25">1.25x</option>
                <option value="1.5">1.5x</option>
                <option value="2">2x</option>
              </select>
            </label>
            <label class="note-speed" aria-label="noteSpeed">
              noteSpeed
              <button id="note-speed-minus-one-button" type="button" class="secondary note-speed-step" aria-label="降低 noteSpeed 1">-1</button>
              <button id="note-speed-minus-point-one-button" type="button" class="secondary note-speed-step" aria-label="降低 noteSpeed 0.1">-0.1</button>
              <output id="note-speed-output">10.5</output>
              <button id="note-speed-plus-point-one-button" type="button" class="secondary note-speed-step" aria-label="提高 noteSpeed 0.1">+0.1</button>
              <button id="note-speed-plus-one-button" type="button" class="secondary note-speed-step" aria-label="提高 noteSpeed 1">+1</button>
            </label>
            <label class="background-brightness" aria-label="backgroundBrightness">
              背景亮度
              <input id="background-brightness-input" type="range" min="60" max="100" step="1" value="100" />
              <output id="background-brightness-output">100%</output>
            </label>
            <label class="alpha-control" aria-label="guideAlpha">
              Guide 浓度
              <input id="guide-alpha-input" type="range" min="0" max="100" step="1" value="50" />
              <output id="guide-alpha-output">50%</output>
            </label>
            <label class="alpha-control" aria-label="holdAlpha">
              长条透明度
              <input id="hold-alpha-input" type="range" min="0" max="100" step="1" value="74" />
              <output id="hold-alpha-output">74%</output>
            </label>
            <label class="audio-volume" aria-label="bgmVolume">
              BGM 音量
              <input id="bgm-volume-input" type="range" min="0" max="100" step="1" value="100" />
              <output id="bgm-volume-output">100%</output>
            </label>
            <label class="audio-volume" aria-label="soundVolume">
              音效音量
              <input id="sound-volume-input" type="range" min="0" max="100" step="1" value="100" />
              <output id="sound-volume-output">100%</output>
            </label>
            <label class="compact-select" aria-label="noteSkin">
              Note Skin
              <select id="note-skin-select">
                <option value="0">Notes 01</option>
                <option value="1">Notes 02</option>
              </select>
            </label>
            <label class="stage-cover" aria-label="stageCover">
              上隐
              <input id="stage-cover-input" type="range" min="0" max="100" step="1" value="0" />
              <output id="stage-cover-output">0%</output>
            </label>
          </div>
          <div class="controls-row controls-row-toggle">
            <label class="toggle-control">
              <input id="low-effects-input" type="checkbox" />
              低特效
            </label>
            <label class="toggle-control">
              <input id="mirror-input" type="checkbox" />
              Mirror
            </label>
            <label class="toggle-control">
              <input id="simultaneous-line-input" type="checkbox" checked />
              双押线
            </label>
            <label class="toggle-control">
              <input id="low-resolution-input" type="checkbox" />
              低分辨率
            </label>
          </div>
          <div class="controls-row controls-row-fullscreen">
            <button id="web-fullscreen-toggle" type="button" class="secondary has-icon" hidden title="网页全屏" aria-label="网页全屏"></button>
            <button id="fullscreen-toggle" type="button" class="secondary has-icon" title="全屏" aria-label="全屏"></button>
            <div class="ios-hint" id="ios-hint" hidden>iPad 请用网页全屏</div>
          </div>
          <div class="warning-text" id="warning-text"></div>
          <div class="local-loader-panel" id="local-loader-panel" hidden>
            <div class="local-loader-title">本地预览模式</div>
            <div class="local-loader-text">未检测到 URL 参数。上传本地文件并填写参数后，点击加载即可预览。</div>
            <form class="local-loader-form" id="local-loader-form">
              <table class="local-loader-table">
                <tbody>
                  <tr>
                    <th><label for="local-sus-input">谱面文件</label></th>
                    <td><input id="local-sus-input" type="file" accept=".sus,.json,text/plain,application/json" required /></td>
                  </tr>
                  <tr>
                    <th><label for="local-bgm-input">BGM（可选）</label></th>
                    <td><input id="local-bgm-input" type="file" accept="audio/*,.mp3,.ogg,.wav,.m4a,.aac,.flac" /></td>
                  </tr>
                  <tr>
                    <th><label for="local-cover-input">曲绘（可选）</label></th>
                    <td><input id="local-cover-input" type="file" accept="image/*" /></td>
                  </tr>
                  <tr>
                    <th><label for="local-offset-input">offset（ms）</label></th>
                    <td><input id="local-offset-input" type="text" inputmode="decimal" placeholder="例如 9000" /></td>
                  </tr>
                  <tr>
                    <th><label for="local-difficulty-input">难度</label></th>
                    <td><input id="local-difficulty-input" type="text" placeholder="0-6 或 EASY/NORMAL/..." /></td>
                  </tr>
                  <tr>
                    <th><label for="local-title-input">曲名</label></th>
                    <td><input id="local-title-input" type="text" /></td>
                  </tr>
                  <tr>
                    <th><label for="local-lyricist-input">作词</label></th>
                    <td><input id="local-lyricist-input" type="text" /></td>
                  </tr>
                  <tr>
                    <th><label for="local-composer-input">作曲</label></th>
                    <td><input id="local-composer-input" type="text" /></td>
                  </tr>
                  <tr>
                    <th><label for="local-arranger-input">编曲</label></th>
                    <td><input id="local-arranger-input" type="text" /></td>
                  </tr>
                  <tr>
                    <th><label for="local-vocal-input">演唱</label></th>
                    <td><input id="local-vocal-input" type="text" /></td>
                  </tr>
                  <tr>
                    <th>自制谱 Info</th>
                    <td>
                      <label class="local-lock-toggle">
                        <input id="local-custom-score-info-input" type="checkbox" />
                        显示自制谱图标和信息
                      </label>
                    </td>
                  </tr>
                  <tr>
                    <th><label for="local-score-title-input">谱面标题</label></th>
                    <td><input id="local-score-title-input" type="text" placeholder="默认使用曲名" /></td>
                  </tr>
                  <tr>
                    <th><label for="local-score-creator-input">谱面作者</label></th>
                    <td><input id="local-score-creator-input" type="text" /></td>
                  </tr>
                  <tr>
                    <th>全屏锁屏组件</th>
                    <td>
                      <label class="local-lock-toggle">
                        <input id="local-show-lock-input" type="checkbox" checked />
                        是否显示锁屏组件
                      </label>
                    </td>
                  </tr>
                </tbody>
              </table>
              <div class="local-loader-actions">
                <button id="local-loader-submit" type="submit">加载本地预览</button>
              </div>
            </form>
          </div>
          <div class="attribution-line">
            Adapted from <a href="https://github.com/crash5band/MikuMikuWorld" target="_blank" rel="noreferrer">MikuMikuWorld</a> by Crash5b (MIT). Ported to browser by watagashi-uni. Project: <a href="https://github.com/watagashi-uni/sekai-mmw-preview-web" target="_blank" rel="noreferrer">sekai-mmw-preview-web</a>.
          </div>
        </section>
      </div>
    </main>
  </div>
`;const so=r.querySelector("#mobile-menu-toggle");so?.addEventListener("click",()=>{r.querySelector("#sidebar-nav")?.classList.toggle("is-open")});const g=r.querySelector("#app-shell"),we=r.querySelector("#preview-panel"),ao=r.querySelector("#preview-canvas"),Se=r.querySelector("#exit-fullscreen-button"),K=r.querySelector("#lock-controls-button"),lt=r.querySelector("#status-layer"),lo=r.querySelector("#status-title"),it=r.querySelector("#status-text"),He=r.querySelector("#status-progress"),De=r.querySelector("#status-progress-fill"),We=r.querySelector("#status-progress-label"),io=r.querySelector("#unlock-layer"),co=r.querySelector("#unlock-button"),uo=r.querySelector("#bgm-loading-layer"),me=r.querySelector(".controls"),C=r.querySelector("#play-toggle"),mo=r.querySelector("#time-readout"),ie=r.querySelector("#progress-input"),je=r.querySelector("#speed-select"),fo=r.querySelector("#note-speed-minus-one-button"),po=r.querySelector("#note-speed-minus-point-one-button"),go=r.querySelector("#note-speed-output"),ho=r.querySelector("#note-speed-plus-point-one-button"),yo=r.querySelector("#note-speed-plus-one-button"),ke=r.querySelector("#background-brightness-input"),vo=r.querySelector("#background-brightness-output"),Pe=r.querySelector("#guide-alpha-input"),bo=r.querySelector("#guide-alpha-output"),Me=r.querySelector("#hold-alpha-input"),wo=r.querySelector("#hold-alpha-output"),Ee=r.querySelector("#bgm-volume-input"),So=r.querySelector("#bgm-volume-output"),Le=r.querySelector("#sound-volume-input"),ko=r.querySelector("#sound-volume-output"),Te=r.querySelector("#note-skin-select"),_e=r.querySelector("#stage-cover-input"),Po=r.querySelector("#stage-cover-output"),xe=r.querySelector("#low-effects-input"),Ce=r.querySelector("#mirror-input"),Ie=r.querySelector("#simultaneous-line-input"),Ae=r.querySelector("#low-resolution-input"),Y=r.querySelector("#web-fullscreen-toggle"),re=r.querySelector("#fullscreen-toggle"),Mo=r.querySelector("#ios-hint"),Eo=r.querySelector("#warning-text"),Lo=r.querySelector("#local-loader-panel"),To=r.querySelector("#local-loader-form"),_o=r.querySelector("#local-sus-input"),xo=r.querySelector("#local-bgm-input"),Co=r.querySelector("#local-cover-input"),Io=r.querySelector("#local-offset-input"),Ao=r.querySelector("#local-difficulty-input"),Bo=r.querySelector("#local-title-input"),No=r.querySelector("#local-lyricist-input"),Fo=r.querySelector("#local-composer-input"),Oo=r.querySelector("#local-arranger-input"),Ro=r.querySelector("#local-vocal-input"),qo=r.querySelector("#local-custom-score-info-input"),$o=r.querySelector("#local-score-title-input"),Uo=r.querySelector("#local-score-creator-input"),Z=r.querySelector("#local-show-lock-input"),Ge=r.querySelector("#local-loader-submit"),c=new Vt,ct=new ResizeObserver(()=>{I()}),Je=`
  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
    <path d="M6 6L18 18M18 6L6 18" />
  </svg>
`,Vo=`
  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
    <path d="M9 4H4v5M20 9V4h-5M15 20h5v-5M4 15v5h5" />
  </svg>
`,Ho=`
  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
    <path d="M4 5h16v12H4zM8 19h8" />
    <path d="M9 9h6v4H9z" />
  </svg>
`,Do=`
  <svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
    <path d="M17 9h-1V7a4 4 0 10-8 0v2H7a2 2 0 00-2 2v8a2 2 0 002 2h10a2 2 0 002-2v-8a2 2 0 00-2-2zM10 9V7a2 2 0 114 0v2h-4zM13 15.73V17a1 1 0 11-2 0v-1.27a2 2 0 112 0z" />
  </svg>
`,Wo=`
  <svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
    <path d="M17 9h-6V7a2 2 0 113.84-.75a1 1 0 001.92-.5A4 4 0 109 7v2H7a2 2 0 00-2 2v8a2 2 0 002 2h10a2 2 0 002-2v-8a2 2 0 00-2-2zm-5 8a2 2 0 110-4a2 2 0 010 4z" />
  </svg>
`,ut=`
  <svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
    <path d="M8 5v14l11-7z" />
  </svg>
`,jo=`
  <svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
    <path d="M6 4h4v16H6zM14 4h4v16h-4z" />
  </svg>
`,te={currentTimeSec:0,durationSec:0,chartEndSec:0,sourceOffsetSec:0,effectiveLeadInSec:9,audioStartDelaySec:0,apStartSec:Number.POSITIVE_INFINITY,transportState:"idle",requiresGesture:!1,hasAudio:!1,warnings:""};let v=!1,N=!1,a={...M},f={...te},dt="",H="",ne=null,ce=!1,ze=0,Ke=!1,se=null,Ye=null,Xe=0,Qe=0,d=!1,P=!1,x=!0,E=!1,T=!0,ae=null,Q=null,ee=!1,mt=!1,$=!1,Be=!1;const R=window.__MMW_DEBUG_ERRORS__??=[];a=Go();function O(e,t,o,n){return typeof e!="number"||!Number.isFinite(e)?t:Math.min(n,Math.max(o,e))}function Go(){try{const e=window.localStorage.getItem(nt);if(!e)return{...M};const t=JSON.parse(e);return{...M,mirror:t.mirror===!0,flickAnimation:!0,holdAnimation:!0,simultaneousLine:t.simultaneousLine!==!1,effectProfile:t.effectProfile===1?1:0,noteSkin:t.noteSkin===1?1:0,noteSpeed:O(t.noteSpeed,M.noteSpeed,1,12),holdAlpha:O(t.holdAlpha,M.holdAlpha,0,1),guideAlpha:O(t.guideAlpha,M.guideAlpha,0,1),stageCover:O(t.stageCover,M.stageCover,0,1),stageOpacity:M.stageOpacity,backgroundBrightness:O(t.backgroundBrightness,M.backgroundBrightness,.6,1),effectOpacity:M.effectOpacity,bgmVolume:O(t.bgmVolume,M.bgmVolume,0,1),soundVolume:O(t.soundVolume,M.soundVolume,0,1)}}catch{return{...M}}}function _(){try{window.localStorage.setItem(nt,JSON.stringify(a))}catch{}}function W(e){const t=typeof e=="string"?e:e instanceof Error?e.stack||e.message:String(e);R.push(t),R.length>60&&R.splice(0,R.length-60),console.error("[preview-debug]",t)}window.addEventListener("error",e=>{const t=e.error instanceof Error?e.error.stack||e.error.message:e.message;W(`window.error: ${t}`)});window.addEventListener("unhandledrejection",e=>{const t=e.reason instanceof Error?e.reason.stack||e.reason.message:String(e.reason);W(`unhandledrejection: ${t}`)});function ue(e,t){return`<span class="btn-icon">${e}</span><span class="btn-label">${t}</span>`}function Jo(){const e=[{key:"background_overlay.png",url:"/assets/mmw/background_overlay.png"},{key:"stage.png",url:"/assets/mmw/stage.png"},{key:"notes.png",url:"/assets/mmw/notes.png"},{key:"notes_01.png",url:"/assets/mmw/notes_01.png"},{key:"notes_02.png",url:"/assets/mmw/notes_02.png"},{key:"longNoteLine.png",url:"/assets/mmw/longNoteLine.png"},{key:"longNoteLine_01.png",url:"/assets/mmw/longNoteLine_01.png"},{key:"longNoteLine_02.png",url:"/assets/mmw/longNoteLine_02.png"},{key:"touchLine_eff.png",url:"/assets/mmw/touchLine_eff.png"},{key:"touchLine_eff_01.png",url:"/assets/mmw/touchLine_eff_01.png"},{key:"touchLine_eff_02.png",url:"/assets/mmw/touchLine_eff_02.png"},{key:"effect.png",url:"/assets/mmw/effect.png"},{key:"overlay/bggen/v3/base.png",url:"/assets/mmw/overlay/bggen/v3/base.png"},{key:"overlay/bggen/v3/bottom.png",url:"/assets/mmw/overlay/bggen/v3/bottom.png"},{key:"overlay/bggen/v3/center_cover.png",url:"/assets/mmw/overlay/bggen/v3/center_cover.png"},{key:"overlay/bggen/v3/center_mask.png",url:"/assets/mmw/overlay/bggen/v3/center_mask.png"},{key:"overlay/bggen/v3/side_cover.png",url:"/assets/mmw/overlay/bggen/v3/side_cover.png"},{key:"overlay/bggen/v3/side_mask.png",url:"/assets/mmw/overlay/bggen/v3/side_mask.png"},{key:"overlay/bggen/v3/windows.png",url:"/assets/mmw/overlay/bggen/v3/windows.png"},{key:"overlay/score/bg.png",url:"/assets/mmw/overlay/score/bg.png"},{key:"overlay/score/fg.png",url:"/assets/mmw/overlay/score/fg.png"},{key:"overlay/score/bar.png",url:"/assets/mmw/overlay/score/bar.png"},{key:"overlay/life/v3/bg.png",url:"/assets/mmw/overlay/life/v3/bg.png"},{key:"overlay/life/v3/normal.png",url:"/assets/mmw/overlay/life/v3/normal.png"},{key:"overlay/combo/pt.png",url:"/assets/mmw/overlay/combo/pt.png"},{key:"overlay/combo/pe.png",url:"/assets/mmw/overlay/combo/pe.png"},{key:"overlay/judge/v3/1.png",url:"/assets/mmw/overlay/judge/v3/1.png"},{key:"overlay/autolive.png",url:"/assets/mmw/overlay/autolive.png"},{key:"overlay/start_grad.png",url:"/assets/mmw/overlay/start_grad.png"},{key:"overlay/custom-score/icon.png",url:"/assets/mmw/overlay/custom-score/icon.png"},{key:"overlay/ap-native/all-perfect.png",url:"/assets/mmw/overlay/ap-native/all-perfect.png"},{key:"overlay/ap-native/all-perfect-line.png",url:"/assets/mmw/overlay/ap-native/all-perfect-line.png"},{key:"overlay/ap-native/flare.png",url:"/assets/mmw/overlay/ap-native/flare.png"},{key:"overlay/ap-native/flash.png",url:"/assets/mmw/overlay/ap-native/flash.png"},{key:"overlay/ap-native/sparkle.png",url:"/assets/mmw/overlay/ap-native/sparkle.png"}];for(const n of["d","c","b","a","s"])e.push({key:`overlay/score/rank/chr/${n}.png`,url:`/assets/mmw/overlay/score/rank/chr/${n}.png`}),e.push({key:`overlay/score/rank/txt/en/${n}.png`,url:`/assets/mmw/overlay/score/rank/txt/en/${n}.png`});for(const n of["0","1","2","3","4","5","6","7","8","9","n","+"]){const s=n==="+"?"plus":n,i=n==="+"?"splus":`s${n}`;e.push({key:`overlay/score/digit/${s}.png`,url:`/assets/mmw/overlay/score/digit/${s}.png`}),e.push({key:`overlay/score/digit/${i}.png`,url:`/assets/mmw/overlay/score/digit/${i}.png`})}for(const n of["0","1","2","3","4","5","6","7","8","9"])e.push({key:`overlay/combo/p${n}.png`,url:`/assets/mmw/overlay/combo/p${n}.png`}),e.push({key:`overlay/combo/b${n}.png`,url:`/assets/mmw/overlay/combo/b${n}.png`}),e.push({key:`overlay/life/v3/digit/${n}.png`,url:`/assets/mmw/overlay/life/v3/digit/${n}.png`}),e.push({key:`overlay/life/v3/digit/s${n}.png`,url:`/assets/mmw/overlay/life/v3/digit/s${n}.png`});const t=[{key:"font/FOT-RodinNTLGPro-DB.ttf",url:"/assets/mmw/font/FOT-RodinNTLGPro-DB.ttf"},{key:"font/FOT-RodinNTLG Pro EB.otf",url:"/assets/mmw/font/FOT-RodinNTLG Pro EB.otf"},{key:"font/NotoSansCJKSC-Black.ttf",url:"/assets/mmw/font/NotoSansCJKSC-Black.ttf"}],o=Object.entries(ro).map(([n,s])=>({key:n,url:s}));return{assets:e,fonts:t,sounds:o}}function zo(){const e=window.__MMW_BOOT_LOCAL_PAYLOAD??null;return delete window.__MMW_BOOT_LOCAL_PAYLOAD,e}function Ko(){const e=navigator.userAgent;return/iPad|iPhone|iPod/.test(e)||navigator.platform==="MacIntel"&&navigator.maxTouchPoints>1}function Yo(){const e=navigator.userAgent;return/iPad/.test(e)||navigator.platform==="MacIntel"&&navigator.maxTouchPoints>1}function k(e,t){lo.textContent=e;const o=R.length>0?`

${R.slice(-4).join(`

`)}`:"";it.textContent=`${t}${o}`,fe(null),lt.hidden=!1}function Ne(){fe(null),lt.hidden=!0}function fe(e){if(!e){He.hidden=!0,De.style.width="0%",We.textContent="";return}const t=e.totalBytes>0,o=t?Math.min(1,e.loadedBytes/e.totalBytes):e.completedItems/Math.max(e.totalItems,1);He.hidden=!1,De.style.width=`${Math.max(0,Math.min(100,o*100))}%`,We.textContent=t?`${Math.round(o*100)}% · ${e.completedItems}/${e.totalItems} 项`:`${e.completedItems}/${e.totalItems} 项`}function Ze(e){const t=Math.max(e,0),o=Math.floor(t/60),n=Math.floor(t%60);return`${String(o).padStart(2,"0")}:${String(n).padStart(2,"0")}`}function de(e){if(!Number.isFinite(e)||e<=0)return"0 B";const t=["B","KB","MB","GB"];let o=e,n=0;for(;o>=1024&&n<t.length-1;)o/=1024,n+=1;return`${o>=100||n===0?Math.round(o):o.toFixed(1)} ${t[n]}`}function q(e){Lo.hidden=!e}function et(e){Ge.disabled=e,Ge.textContent=e?"正在加载…":"加载本地预览"}function B(e){const t=e.value.trim();return t===""?null:t}function Xo(e){const t=e.value.trim();if(t==="")return null;const o=Number.parseFloat(t);if(!Number.isFinite(o))throw new Error("offset 必须是数字（毫秒）。");return o}async function Qo(e){if(typeof window>"u"||!("caches"in window))return null;try{const t=new URL(e,window.location.href);if(t.origin!==window.location.origin)return null;const o=await caches.match(t.href)??await caches.match(t.href,{ignoreSearch:!0});return o?.ok?o.arrayBuffer():null}catch{return null}}async function Zo(e,t,o){if(typeof window<"u"&&"caches"in window&&t.ok){const p=new URL(e,window.location.href);if(p.origin===window.location.origin){const w=t.clone();caches.open(no).then(m=>m.put(p.href,w)).catch(()=>{})}}const n=Number(t.headers.get("content-length")||0);if(!t.body){const p=await t.arrayBuffer();return o?.(p.byteLength,n||p.byteLength),p}const s=t.body.getReader(),i=[];let u=0;for(;;){const{done:p,value:w}=await s.read();if(p)break;w&&(i.push(w),u+=w.byteLength,o?.(u,n))}const l=new Uint8Array(u);let h=0;for(const p of i)l.set(p,h),h+=p.byteLength;return o?.(u,n||u),l.buffer}async function ft(e,t,o){const n=await Qo(e);if(n)return{buffer:n,cacheHit:!0};const s=new AbortController,i=window.setTimeout(()=>s.abort(),t);try{const u=await fetch(e,{signal:s.signal});if(!u.ok)throw new Error(`Failed to fetch resource: ${u.status} ${u.statusText}`);return{buffer:await Zo(e,u,o),cacheHit:!1}}finally{window.clearTimeout(i)}}async function le(e,t,o){return(await ft(e,t,o)).buffer}function D(e){return new Uint8Array(e)}function en(e){return{title:e.title,lyricist:e.lyricist,composer:e.composer,arranger:e.arranger,vocal:e.vocal,difficulty:e.difficulty,customScoreInfo:e.customScoreInfo,scoreTitle:e.scoreTitle,scoreCreator:e.scoreCreator}}function tn(){return[dt,H,f.warnings,...R.slice(-2)].map(e=>e.trim()).filter(Boolean).join(" | ")}async function on(){return ne||(ne=(async()=>{const e=Jo(),t=[...e.assets.map(l=>({...l,kind:"asset",label:"静态贴图"})),...e.fonts.map(l=>({...l,kind:"font",label:"字体资源"})),...e.sounds.map(l=>({...l,kind:"sound",label:"音效资源"}))],o=new Map;let n=0;const s=(l,h,p,w)=>{o.set(h,{loaded:p,total:w});let m=0,b=0;for(const V of o.values())m+=V.loaded,b+=V.total;it.textContent=b>0?`正在下载并缓存 ${l}。已下载 ${de(m)} / ${de(b)}。`:`正在下载并缓存 ${l}。`,fe({completedItems:n,loadedBytes:m,totalBytes:b,totalItems:t.length})},i=async l=>{const h=await ft(l.url,X,(w,m)=>s(l.label,l.url,w,m)),p=D(h.buffer);if(n+=1,h.cacheHit||s(l.label,l.url,p.byteLength,p.byteLength),l.kind==="asset"){await c.preloadAsset(l.key,p);return}if(l.kind==="font"){await c.preloadFont(l.key,p);return}if(l.kind==="sound"){await c.preloadSound(l.key,p);return}};await Promise.all(t.filter(l=>l.kind==="asset").map(i)),await Promise.all(t.filter(l=>l.kind==="font").map(i)),(await Promise.allSettled(t.filter(l=>l.kind==="sound").map(i))).some(l=>l.status==="rejected")&&(dt="部分 key 音资源加载失败，可能会缺少音效。")})(),ne)}function pt(e,t){if(e<=0||t<=0)return{width:1,height:1,dpr:1};const o=Math.max(1,Math.round(e)),n=Math.max(1,Math.round(t)),s=$?Zt:Xt,i=$?eo:Qt,u=typeof window>"u"?1:Math.min(Math.max(window.devicePixelRatio||1,1),3),l=Math.min(u,Math.max(1,s/o),Math.max(1,i/n));return{width:o,height:n,dpr:l}}function I(){if(!v)return;const e=we.getBoundingClientRect(),t=pt(e.width,e.height);c.resize(t.width,t.height,t.dpr)}function L(e=!1){const t=performance.now();if(!e&&t-Xe<to)return;Xe=t;const o=f.transportState==="playing"?"playing":"paused";if(ie.max=String(f.durationSec||0),ie.value=String(Math.min(f.currentTimeSec,f.durationSec||f.currentTimeSec)),mo.textContent=`${Ze(f.currentTimeSec)} / ${Ze(f.durationSec)}`,C.dataset.state!==o){const n=o==="playing"?"暂停":"播放";C.innerHTML=ue(o==="playing"?jo:ut,n),C.title=n,C.setAttribute("aria-label",n),C.dataset.state=o}C.disabled=!N,io.hidden=!f.requiresGesture,uo.hidden=!0,Eo.textContent=tn()}function gt(e){return e.name.toLowerCase().endsWith(".json")?"custom-score-json":"sus"}function nn(e){return e.customScoreJson?{key:"json",url:e.customScoreJson,format:"custom-score-json"}:{key:"sus",url:e.sus,format:"sus"}}function rn(e,t,o){return o==="custom-score-json"?e.rawOffsetMs??0:-Kt(e.rawOffsetMs,t)}async function Fe(e,t,o,n,s){N=!1,ce=!1,H="";const i=rn(e,t,o),u=Math.max(i,Yt);let l=t,h=o;o==="sus"&&(k("正在转换谱面","正在使用 sus2json wasm 转换 SUS。"),l=await Wt(t),h="custom-score-json"),k("正在初始化谱面",`正在把${h==="custom-score-json"?"自制 JSON":" SUS"}、背景、HUD 和音频交给 wasm。`),await c.loadSession({scoreText:l,scoreFormat:h,sourceOffsetMs:i,effectiveLeadInMs:u,bgmBytes:n,coverBytes:s,metadata:en(e)}),c.setPreviewConfig(a),c.setAudioVolumes(a.bgmVolume,a.soundVolume),c.seek(0),c.pause(),c.renderFrame(),f=c.getStateSnapshot(),N=!0,Ne(),L(!0)}async function sn(e){const t=nn(e),o=[t,...e.bgm?[{key:"bgm",url:e.bgm}]:[],...e.cover?[{key:"cover",url:e.cover}]:[]],n=new Map,s=(m,b,V)=>{n.set(m,{loaded:b,total:V});let J=0,oe=0,Re=0;for(const z of n.values())J+=z.loaded,oe+=z.total,z.total>0&&z.loaded>=z.total&&(Re+=1);k("正在下载谱面资源",oe>0?`已下载 ${de(J)} / ${de(oe)}。`:"正在下载谱面、BGM 与曲绘…"),fe({completedItems:Re,loadedBytes:J,totalBytes:oe,totalItems:o.length})},i=e.bgm?le(e.bgm,X,(m,b)=>s("bgm",m,b)).then(D).catch(m=>(H=m instanceof Error?`${m.message}，已切换为静音预览。`:"BGM 加载失败，已切换为静音预览。",null)):Promise.resolve(null),u=e.cover?le(e.cover,X,(m,b)=>s("cover",m,b)).then(D).catch(m=>(H=m instanceof Error?`${m.message}，已使用默认背景。`:"曲绘加载失败，已使用默认背景。",null)):Promise.resolve(null),l=le(t.url,X,(m,b)=>s(t.key,m,b)).then(m=>new TextDecoder().decode(m)),[h,p,w]=await Promise.all([l,i,u]);await Fe(e,h,t.format,p,w)}function an(e){return!e||typeof e!="object"||Array.isArray(e)?!1:e.type==="sekai-mmw-preview:load"}function ln(e){return e.searchParams.get("post")==="1"||e.searchParams.get("postMessage")==="1"}function ht(){window.opener?.postMessage({type:"sekai-mmw-preview:ready"},"*")}function cn(e){if(typeof e.scoreText=="string"&&e.scoreText.trim())return{scoreText:e.scoreText,scoreFormat:e.scoreFormat??"sus"};if(typeof e.susText=="string"&&e.susText.trim())return{scoreText:e.susText,scoreFormat:"sus"};if(e.customScoreJson)return{scoreText:typeof e.customScoreJson=="string"?e.customScoreJson:JSON.stringify(e.customScoreJson),scoreFormat:"custom-score-json"};throw new Error("postMessage 谱面内容为空")}function tt(e,t){if(!e)return null;for(const o of t){const n=e[o];if(typeof n=="string"&&n.trim())return n.trim()}return null}function un(e){const t=e.info&&typeof e.info=="object"&&!Array.isArray(e.info)?e.info:null,o=e.scoreTitle??tt(t,["title","scoreTitle","name"]),n=e.scoreCreator??tt(t,["creator","scoreCreator","author","userName"]);return{enabled:e.customScoreInfo===!0||t!==null||!!o||!!n,scoreTitle:o,scoreCreator:n}}async function ot(e,t){if(!e)return null;try{return await le(e,X).then(D)}catch(o){return H=o instanceof Error?`${o.message}，${t==="bgm"?"已切换为静音预览。":"已使用默认背景。"}`:t==="bgm"?"BGM 加载失败，已切换为静音预览。":"曲绘加载失败，已使用默认背景。",null}}async function yt(e){if(!v){se=e,q(!1),k("正在等待预览器初始化","已收到父页面发送的谱面，正在等待 wasm 准备完成。");return}if(e.requestId&&e.requestId===Ye)return;e.requestId&&(Ye=e.requestId);const t=++ze,{scoreText:o,scoreFormat:n}=cn(e),s=un(e);q(!1),k("正在接收谱面","正在从父页面接收谱面数据。");const i={bgm:e.bgm??null,cover:e.cover??null,rawOffsetMs:typeof e.rawOffsetMs=="number"?e.rawOffsetMs:null,title:e.title??null,lyricist:e.lyricist??null,composer:e.composer??null,arranger:e.arranger??null,vocal:e.vocal??null,difficulty:e.difficulty??null,customScoreInfo:s.enabled,scoreTitle:s.scoreTitle,scoreCreator:s.scoreCreator};k("正在下载附加资源","正在下载 BGM 与曲绘。");const[u,l]=await Promise.all([ot(e.bgm,"bgm"),ot(e.cover,"cover")]);t===ze&&await Fe(i,o,n,u,l)}function dn(){Ke||(Ke=!0,window.addEventListener("message",e=>{e.source!==window.opener&&e.source!==window.parent||an(e.data)&&yt(e.data).catch(t=>{W(t);const o=t instanceof Error?t.message:"Unknown error";f={...te,transportState:"error",warnings:o},k("postMessage 预览加载失败",o),L(!0)})}),v&&ht())}async function vt(e){const t=e.scoreFormat??gt(e.susFile),[o,n,s]=await Promise.all([e.susFile.text(),e.bgmFile?e.bgmFile.arrayBuffer().then(D):Promise.resolve(null),e.coverFile?e.coverFile.arrayBuffer().then(D):Promise.resolve(null)]);typeof e.showLockControlsButton=="boolean"&&(Z.checked=e.showLockControlsButton,Mt(e.showLockControlsButton));const i={sus:t==="custom-score-json"?"":`local:///${encodeURIComponent(e.susFile.name||"chart.sus")}`,customScoreJson:t==="custom-score-json"?`local:///${encodeURIComponent(e.susFile.name||"chart.json")}`:null,bgm:e.bgmFile?`local:///${encodeURIComponent(e.bgmFile.name||"song")}`:null,cover:e.coverFile?`local:///${encodeURIComponent(e.coverFile.name||"cover")}`:null,rawOffsetMs:e.rawOffsetMs,title:e.title,lyricist:e.lyricist,composer:e.composer,arranger:e.arranger,vocal:e.vocal,difficulty:e.difficulty,customScoreInfo:e.customScoreInfo,scoreTitle:e.scoreTitle,scoreCreator:e.scoreCreator};await Fe(i,o,t,n,s)}async function mn(e){e.preventDefault();const t=_o.files?.[0];if(!t){k("缺少谱面文件","请选择本地 SUS 或自制 JSON 谱面文件。");return}et(!0);try{await vt({susFile:t,scoreFormat:gt(t),bgmFile:xo.files?.[0]??null,coverFile:Co.files?.[0]??null,rawOffsetMs:Xo(Io),title:B(Bo),lyricist:B(No),composer:B(Fo),arranger:B(Oo),vocal:B(Ro),difficulty:B(Ao),customScoreInfo:qo.checked,scoreTitle:B($o),scoreCreator:B(Uo),showLockControlsButton:Z.checked}),q(!1)}catch(o){W(o);const n=o instanceof Error?o.message:"Unknown error";f={...te,transportState:"error",warnings:n},k("本地预览加载失败",n),L(!0)}finally{et(!1)}}function U(){ae!==null&&(window.clearTimeout(ae),ae=null)}function Oe(){const e=window.visualViewport,t=Math.round(e?.width??window.innerWidth),o=Math.round(e?.height??window.innerHeight);g.style.setProperty("--pseudo-fullscreen-width",`${t}px`),g.style.setProperty("--pseudo-fullscreen-height",`${o}px`)}function fn(){g.style.removeProperty("--pseudo-fullscreen-width"),g.style.removeProperty("--pseudo-fullscreen-height")}function pn(){Q&&(Q(),Q=null)}function gn(){const e=d&&!P;document.body.style.overflow=e?"hidden":"",document.documentElement.style.overflow=e?"hidden":"",document.body.style.overscrollBehavior=e?"none":"",document.documentElement.style.overscrollBehavior=e?"none":""}function hn(){if(!(ee&&d&&!P)){pn();return}if(Q)return;const t=u=>!!u?.closest("button, input, select, label, a"),o=u=>{t(u.target)||u.preventDefault()},n=u=>{u.touches.length!==1||t(u.target)||(g.scrollTop<=0&&(g.scrollTop=1),g.scrollTop+g.clientHeight>=g.scrollHeight&&(g.scrollTop=Math.max(1,g.scrollHeight-g.clientHeight-1)))},s=document.body.style.touchAction,i=document.documentElement.style.touchAction;document.body.style.touchAction="none",document.documentElement.style.touchAction="none",document.addEventListener("touchmove",o,{passive:!1}),g.addEventListener("touchstart",n,{passive:!0}),Q=()=>{document.removeEventListener("touchmove",o),g.removeEventListener("touchstart",n),document.body.style.touchAction=s,document.documentElement.style.touchAction=i}}function bt(){return d&&!T}function F(){const e=bt();g.classList.toggle("fullscreen-mode",d),g.classList.toggle("pseudo-fullscreen-mode",d&&!P),Se.hidden=!d||e,K.hidden=!d||!T,Y.hidden=!ee||d,Mo.hidden=!mt||d,Se.innerHTML=Je,K.innerHTML=E?Do:Wo,K.title=E?"解锁控制栏":"锁定控制栏",K.setAttribute("aria-label",E?"解锁控制栏":"锁定控制栏");const t=d&&(e?!x:E||!x);me.classList.toggle("hidden-controls",t);const o=d?"退出全屏":ee?"系统全屏":"全屏",n=d?Je:Vo;re.innerHTML=ue(n,o),re.title=o,re.setAttribute("aria-label",o),Y.innerHTML=ue(Ho,"网页全屏"),Y.title="网页全屏",Y.setAttribute("aria-label","网页全屏"),d&&!P?Oe():fn(),gn(),hn()}function wt(){x=!0,F()}function St(){x=!1,F()}function j(){!d||E||(wt(),U(),ae=window.setTimeout(()=>{St()},oo))}function kt(){P=!1,d=!1,E=!1,x=!0,U(),F()}function yn(){P=!1,d=!0,x=T,E=!1,Oe(),F(),U(),T&&j(),I()}function Pt(){const e=document;if((document.fullscreenElement??e.webkitFullscreenElement??null)===g){P=!0,d=!0,E=!1,x=T,F(),U(),T&&j(),I();return}if(P){try{screen.orientation.unlock?.()}catch{}kt(),I()}}async function vn(){const e=g;try{if(e.requestFullscreen)await e.requestFullscreen();else if(e.webkitRequestFullscreen)await e.webkitRequestFullscreen();else throw new Error("Fullscreen API unavailable");P=!0,d=!0}catch{P=!1,d=!0}try{await screen.orientation.lock?.("landscape")}catch{}x=T,E=!1,F(),U(),T&&j(),I()}async function pe(){try{screen.orientation.unlock?.()}catch{}if(P){const e=document;try{document.fullscreenElement?await document.exitFullscreen():e.webkitFullscreenElement&&e.webkitExitFullscreen&&await e.webkitExitFullscreen()}catch{}}kt(),I()}function G(e){d&&(bt()&&e.type==="mousemove"||j())}function ge(){!d||P||(Oe(),I())}function Mt(e){T=e,T?d&&(x=!0):(E=!1,x=!1,U()),F(),d&&T&&j()}function A(e,t){let o=!1;e.addEventListener("touchend",n=>{n.cancelable&&n.preventDefault(),o=!0,t()},{passive:!1}),e.addEventListener("click",()=>{if(o){o=!1;return}t()})}document.addEventListener("touchend",e=>{const t=performance.now();t-Qe<320&&e.cancelable&&e.preventDefault(),Qe=t},{passive:!1});function Et(e){const t=Math.round(e*10)/10,o=Math.min(12,Math.max(1,t));a={...a,noteSpeed:o},go.value=o.toFixed(1),_(),v&&c.setPreviewConfig(a)}function he(e){Et(a.noteSpeed+e)}function Lt(e){const t=Math.min(100,Math.max(60,Math.round(e)));a={...a,backgroundBrightness:t/100},ke.value=String(t),vo.value=`${t}%`,_(),v&&c.setPreviewConfig(a)}function Tt(e){const t=Math.min(100,Math.max(0,Math.round(e)));a={...a,guideAlpha:t/100},Pe.value=String(t),bo.value=`${t}%`,_(),v&&c.setPreviewConfig(a)}function _t(e){const t=Math.min(100,Math.max(0,Math.round(e)));a={...a,holdAlpha:t/100},Me.value=String(t),wo.value=`${t}%`,_(),v&&c.setPreviewConfig(a)}function xt(e){const t=Math.min(100,Math.max(0,Math.round(e)));a={...a,bgmVolume:t/100},Ee.value=String(t),So.value=`${t}%`,_(),v&&c.setAudioVolumes(a.bgmVolume,a.soundVolume)}function Ct(e){const t=Math.min(100,Math.max(0,Math.round(e)));a={...a,soundVolume:t/100},Le.value=String(t),ko.value=`${t}%`,_(),v&&c.setAudioVolumes(a.bgmVolume,a.soundVolume)}function It(e){const t=e===1?1:0;a={...a,noteSkin:t},Te.value=String(t),_(),v&&c.setPreviewConfig(a)}function At(e){const t=Math.min(100,Math.max(0,Math.round(e)));a={...a,stageCover:t/100},_e.value=String(t),Po.value=`${t}%`,_(),v&&c.setPreviewConfig(a)}function Bt(e){a={...a,mirror:e},Ce.checked=e,_(),v&&c.setPreviewConfig(a)}function Nt(e){a={...a,simultaneousLine:e},Ie.checked=e,_(),v&&c.setPreviewConfig(a)}function Ft(e){a={...a,effectProfile:e?1:0,effectOpacity:1},xe.checked=e,_(),v&&c.setPreviewConfig(a)}async function bn(){try{dn();const e=new URL(window.location.href);k("正在加载 MMW 资源",Be?"初始化 wasm 播放器与原生 Overlay 贴图、字体、音效中。首次加载字体文件很大（约 20MB），请耐心等待。":"初始化 wasm 播放器与原生 Overlay 贴图、字体、音效中。");const t=we.getBoundingClientRect(),o=t.width||1280,n=t.height||720,s=pt(o,n);await c.init(ao,s.width,s.height,s.dpr),await on();try{window.localStorage.setItem(st,"1")}catch{}c.setPreviewConfig(a),c.setAudioVolumes(a.bgmVolume,a.soundVolume),v=!0,ct.observe(we),I(),ht();const i=zo();if(i){q(!1),await vt(i);return}if(se){const l=se;se=null,await yt(l);return}if(ln(e)){Ne(),q(!1),k("等待谱面数据","正在等待父页面发送 3D 预览数据。"),L(!0);return}if([...e.searchParams.keys()].length===0){Ne(),q(!0),H="未检测到 URL 参数，请在下方上传本地文件。",L(!0);return}q(!1);const u=Jt(e);await sn(u)}catch(e){W(e);const t=e instanceof Error?e.message:"Unknown error";f={...te,transportState:"error",warnings:t},k("预览加载失败",t),L(!0)}}function Ot(){if(v&&N)try{c.renderFrame(),f=c.getStateSnapshot(),f.transportState==="error"&&(N=!1,k("预览运行失败",f.warnings||"Wasm preview entered error state."))}catch(e){W(e);const t=e instanceof Error?e.message:"Unknown render error";N=!1,f={...te,transportState:"error",warnings:t},k("预览运行失败",t)}L(),window.requestAnimationFrame(Ot)}A(C,()=>{(async()=>{if(!N)return;if(f.transportState==="playing"){c.pause(),f=c.getStateSnapshot(),L(!0);return}f.durationSec>0&&f.currentTimeSec>=f.durationSec-.01&&(c.seek(0),c.renderFrame(),f=c.getStateSnapshot()),ce=!await c.play(),f=c.getStateSnapshot(),L(!0)})()});co.addEventListener("click",()=>{(async()=>(await c.unlockAudio()&&ce&&(await c.play(),ce=!1),f=c.getStateSnapshot(),L(!0)))()});ie.addEventListener("input",()=>{N&&(c.seek(Number(ie.value)),c.renderFrame(),f=c.getStateSnapshot(),L(!0))});je.addEventListener("change",()=>{if(!v)return;const e=Number(je.value);c.setPlaybackRate(e),f=c.getStateSnapshot(),L(!0)});A(fo,()=>{he(-1)});A(po,()=>{he(-.1)});A(ho,()=>{he(.1)});A(yo,()=>{he(1)});ke.addEventListener("input",()=>{Lt(Number(ke.value))});Pe.addEventListener("input",()=>{Tt(Number(Pe.value))});Me.addEventListener("input",()=>{_t(Number(Me.value))});Ee.addEventListener("input",()=>{xt(Number(Ee.value))});Le.addEventListener("input",()=>{Ct(Number(Le.value))});Te.addEventListener("change",()=>{It(Number(Te.value))});_e.addEventListener("input",()=>{At(Number(_e.value))});xe.addEventListener("change",()=>{Ft(xe.checked)});Ce.addEventListener("change",()=>{Bt(Ce.checked)});Ie.addEventListener("change",()=>{Nt(Ie.checked)});Ae.addEventListener("change",()=>{$=Ae.checked;try{window.localStorage.setItem(rt,$?"1":"0")}catch{}I()});To.addEventListener("submit",e=>{mn(e)});Z.addEventListener("change",()=>{Mt(Z.checked)});A(re,()=>{d?pe():vn()});A(Y,()=>{if(d&&!P){pe();return}d||yn()});A(Se,()=>{d&&pe()});A(K,()=>{d&&(E=!E,U(),E?St():(wt(),j()))});g.addEventListener("mousemove",G);g.addEventListener("pointerdown",G);g.addEventListener("touchstart",G,{passive:!0});me.addEventListener("mousemove",G);me.addEventListener("pointerdown",G);me.addEventListener("touchstart",G,{passive:!0});window.addEventListener("resize",ge);window.addEventListener("orientationchange",ge);window.visualViewport?.addEventListener("resize",ge);window.visualViewport?.addEventListener("scroll",ge);document.addEventListener("fullscreenchange",Pt);document.addEventListener("webkitfullscreenchange",Pt);document.addEventListener("keydown",e=>{e.key==="Escape"&&d&&!P&&(e.preventDefault(),pe())});window.addEventListener("beforeunload",()=>{ct.disconnect(),c.dispose()});ee=Ko();mt=Yo();g.classList.toggle("ios-device",ee);T=Z.checked;try{$=window.localStorage.getItem(rt)==="1"}catch{$=!1}Ae.checked=$;try{Be=window.localStorage.getItem(st)!=="1"}catch{Be=!0}Et(a.noteSpeed);Lt(a.backgroundBrightness*100);Tt(a.guideAlpha*100);_t(a.holdAlpha*100);xt(a.bgmVolume*100);Ct(a.soundVolume*100);It(a.noteSkin);At(a.stageCover*100);Bt(a.mirror);Nt(a.simultaneousLine);Ft(a.effectProfile===1);C.innerHTML=ue(ut,"播放");C.dataset.state="paused";F();L(!0);bn();window.__mmwPlayer=c;window.__mmwRender=()=>{try{return c.renderFrame(),Number(c.getStateSnapshot().currentTimeSec)}catch{return-1}};window.requestAnimationFrame(Ot);
