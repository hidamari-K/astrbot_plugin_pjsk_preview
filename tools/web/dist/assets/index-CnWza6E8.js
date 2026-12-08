const __vite__mapDeps=(i,m=__vite__mapDeps,d=(m.f||(m.f=["assets/previewApp-CtJSYEPz.js","assets/previewApp-CJPxBegz.css"])))=>i.map(i=>d[i]);
(function(){const o=document.createElement("link").relList;if(o&&o.supports&&o.supports("modulepreload"))return;for(const t of document.querySelectorAll('link[rel="modulepreload"]'))c(t);new MutationObserver(t=>{for(const a of t)if(a.type==="childList")for(const i of a.addedNodes)i.tagName==="LINK"&&i.rel==="modulepreload"&&c(i)}).observe(document,{childList:!0,subtree:!0});function r(t){const a={};return t.integrity&&(a.integrity=t.integrity),t.referrerPolicy&&(a.referrerPolicy=t.referrerPolicy),t.crossOrigin==="use-credentials"?a.credentials="include":t.crossOrigin==="anonymous"?a.credentials="omit":a.credentials="same-origin",a}function c(t){if(t.ep)return;t.ep=!0;const a=r(t);fetch(t.href,a)}})();const O="modulepreload",T=function(e){return"/"+e},k={},_=function(o,r,c){let t=Promise.resolve();if(r&&r.length>0){let b=function(d){return Promise.all(d.map(u=>Promise.resolve(u).then(f=>({status:"fulfilled",value:f}),f=>({status:"rejected",reason:f}))))};document.getElementsByTagName("link");const i=document.querySelector("meta[property=csp-nonce]"),n=i?.nonce||i?.getAttribute("nonce");t=b(r.map(d=>{if(d=T(d),d in k)return;k[d]=!0;const u=d.endsWith(".css"),f=u?'[rel="stylesheet"]':"";if(document.querySelector(`link[href="${d}"]${f}`))return;const s=document.createElement("link");if(s.rel=u?"stylesheet":O,u||(s.as="script"),s.crossOrigin="",s.href=d,n&&s.setAttribute("nonce",n),document.head.appendChild(s),u)return new Promise((h,p)=>{s.addEventListener("load",h),s.addEventListener("error",()=>p(new Error(`Unable to preload CSS for ${d}`)))})}))}function a(i){const n=new Event("vite:preloadError",{cancelable:!0});if(n.payload=i,window.dispatchEvent(n),!n.defaultPrevented)throw i}return t.then(i=>{for(const n of i||[])n.status==="rejected"&&a(n.reason);return o().catch(a)})};function A(e={}){const{immediate:o=!1,onNeedRefresh:r,onOfflineReady:c,onRegistered:t,onRegisteredSW:a,onRegisterError:i}=e;let n,b,d;const u=async(s=!0)=>{await b,d?.()};async function f(){if("serviceWorker"in navigator){if(n=await _(async()=>{const{Workbox:s}=await import("./workbox-window.prod.es5-BIl4cyR9.js");return{Workbox:s}},[]).then(({Workbox:s})=>new s("/sw.js",{scope:"/",type:"classic"})).catch(s=>{i?.(s)}),!n)return;d=()=>{n?.messageSkipWaiting()};{let s=!1;const h=()=>{s=!0,n?.addEventListener("controlling",p=>{p.isUpdate&&window.location.reload()}),r?.()};n.addEventListener("installed",p=>{typeof p.isUpdate>"u"?typeof p.isExternal<"u"&&p.isExternal?h():!s&&c?.():p.isUpdate||c?.()}),n.addEventListener("waiting",h)}n.register({immediate:o}).then(s=>{a?a("/sw.js",s):t?.(s)}).catch(s=>{i?.(s)})}}return b=f(),u}const E="mmw-pwa-toast-style",g="mmw-pwa-toast-host";function q(){if(document.getElementById(E))return;const e=document.createElement("style");e.id=E,e.textContent=`
    #${g} {
      position: fixed;
      right: max(14px, env(safe-area-inset-right));
      bottom: max(14px, env(safe-area-inset-bottom));
      z-index: 2147483000;
      display: flex;
      flex-direction: column;
      align-items: flex-end;
      gap: 10px;
      pointer-events: none;
    }

    .mmw-pwa-toast {
      width: min(90vw, 360px);
      border-radius: 14px;
      border: 1px solid rgba(158, 203, 246, 0.34);
      background:
        linear-gradient(152deg, rgba(12, 25, 42, 0.93), rgba(8, 16, 28, 0.92)),
        linear-gradient(180deg, rgba(255, 255, 255, 0.08), transparent 52%);
      color: #eef7ff;
      box-shadow:
        0 14px 38px rgba(0, 0, 0, 0.42),
        inset 0 1px 0 rgba(255, 255, 255, 0.08);
      backdrop-filter: blur(10px) saturate(122%);
      pointer-events: auto;
      padding: 12px 12px 10px;
    }

    .mmw-pwa-toast-title {
      margin: 0;
      font-size: 0.98rem;
      font-weight: 800;
      letter-spacing: 0.01em;
      color: #f3f9ff;
    }

    .mmw-pwa-toast-body {
      margin: 6px 0 0;
      font-size: 0.87rem;
      line-height: 1.45;
      color: rgba(224, 239, 255, 0.84);
    }

    .mmw-pwa-toast-actions {
      margin-top: 10px;
      display: flex;
      justify-content: flex-end;
      gap: 8px;
    }

    .mmw-pwa-toast button {
      border: 1px solid rgba(164, 201, 238, 0.28);
      border-radius: 999px;
      padding: 6px 12px;
      font: inherit;
      font-size: 0.82rem;
      font-weight: 700;
      cursor: pointer;
      color: #e9f5ff;
      background: rgba(24, 44, 68, 0.84);
    }

    .mmw-pwa-toast button:hover {
      background: rgba(34, 58, 87, 0.9);
    }

    .mmw-pwa-toast button.primary {
      border-color: rgba(167, 211, 253, 0.52);
      color: #f7fbff;
      background: linear-gradient(180deg, rgba(86, 146, 212, 0.92), rgba(58, 103, 162, 0.94));
      box-shadow: 0 8px 16px rgba(51, 100, 160, 0.35);
    }

    .mmw-pwa-toast button.primary:disabled {
      opacity: 0.72;
      cursor: default;
    }

    @media (max-width: 640px) {
      #${g} {
        right: max(10px, env(safe-area-inset-right));
        bottom: max(10px, env(safe-area-inset-bottom));
      }

      .mmw-pwa-toast {
        width: min(95vw, 360px);
      }
    }
  `,document.head.appendChild(e)}function W(){const e=document.getElementById(g);if(e)return e;const o=document.createElement("div");return o.id=g,document.body.appendChild(o),o}function P(e,o){const r=document.createElement("div");r.className="mmw-pwa-toast";const c=document.createElement("p");c.className="mmw-pwa-toast-title",c.textContent=e,r.appendChild(c);const t=document.createElement("p");t.className="mmw-pwa-toast-body",t.textContent=o,r.appendChild(t);const a=document.createElement("div");return a.className="mmw-pwa-toast-actions",r.appendChild(a),{toast:r,actions:a}}function v(e){e&&e.remove()}function R(){if(typeof window>"u"||!("serviceWorker"in navigator)||window.__MMW_PWA_BOOTED__)return;window.__MMW_PWA_BOOTED__=!0,q();const e=W();let o=null,r=null;const c=A({immediate:!0,onNeedRefresh(){if(o)return;r&&(v(r),r=null);const{toast:t,actions:a}=P("发现新版本","点击立即更新以加载最新资源。"),i=document.createElement("button");i.type="button",i.textContent="稍后",i.addEventListener("click",()=>{v(o),o=null});const n=document.createElement("button");n.type="button",n.className="primary",n.textContent="立即更新",n.addEventListener("click",async()=>{try{n.disabled=!0,n.textContent="更新中…",await c(!0)}catch{n.disabled=!1,n.textContent="立即更新"}}),a.appendChild(i),a.appendChild(n),e.appendChild(t),o=t},onOfflineReady(){if(r||o)return;const{toast:t,actions:a}=P("资源缓存完成","离线模式已可用，后续加载会更快。"),i=document.createElement("button");i.type="button",i.textContent="知道了",i.addEventListener("click",()=>{v(r),r=null}),a.appendChild(i),e.appendChild(t),r=t,window.setTimeout(()=>{v(r),r=null},5200)},onRegisterError(t){console.error("[PWA] register failed:",t)}})}const C=document.querySelector("#app");if(!C)throw new Error("Missing app root.");const l=C;function L(e){return e.endsWith("/")&&e!=="/"?e.slice(0,-1):e}const j=new URL(window.location.href);L(j.pathname);R();function U(e){return["sus","json","customScoreJson","scoreJson","config","cfg","bgm","cover","offset","post","postMessage"].some(r=>e.searchParams.has(r))}const D=[{href:"/",label:"主页"},{href:"/upload",label:"加载自制谱"},{href:"/preview",label:"预览页"},{href:"/about",label:"关于"},{href:"https://viewer.unipjsk.com/musics",label:"官服歌曲",external:!0}];function m(e){const o=e.value.trim();return o===""?null:o}function B(e){const o=e.value.trim();if(o==="")return null;const r=Number.parseFloat(o);return Number.isFinite(r)?r:null}async function N(e){e&&(window.__MMW_BOOT_LOCAL_PAYLOAD=e),await _(()=>import("./previewApp-CtJSYEPz.js"),__vite__mapDeps([0,1]))}function y(e,o){const r=D.map(t=>{const a=!t.external&&t.href===o?"is-active":"",i=t.external?' target="_blank" rel="noreferrer"':"";return`<a href="${t.href}" class="nav-link ${a}"${i}>${t.label}</a>`}).join("");l.innerHTML=`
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
          ${r}
        </nav>
      </aside>
      <main class="app-main">
        ${e}
      </main>
    </div>
  `;const c=l.querySelector("#mobile-menu-toggle");c&&c.addEventListener("click",()=>{const t=l.querySelector("#sidebar-nav");t&&t.classList.toggle("is-open")})}function J(){document.title="PJSK谱面在线预览 | 主页",y(`
    <section class="hero">
      <img src="/assets/landing/chart.webp" alt="chart preview" />
      <div class="hero-body">
        <h1 class="hero-title">Project SEKAI 音游谱面预览工具</h1>
        <p class="hero-text">支持 SUS 与谱面 Maker 自制 JSON 解析、完整 HUD、开场信息与特效。你可以快速加载自制谱面，或直接跳转官服歌曲浏览页面进行选曲预览。</p>
        <div class="home-actions">
          <a class="action-button" href="/upload">加载自制谱</a>
          <a class="action-button secondary" href="https://viewer.unipjsk.com/musics" target="_blank" rel="noreferrer">预览官服歌曲</a>
        </div>
      </div>
    </section>
  `,"/")}function $(){document.title="PJSK谱面在线预览 | 加载自制谱",y(`
    <section class="upload-card">
      <h1 class="upload-title">加载自制谱</h1>
      <p class="upload-text">选择本地 SUS 或谱面 Maker 自制 JSON 文件并填写基础信息，然后直接进入预览页。上传只在本地浏览器中处理，不会上传到服务器。</p>
      <form class="upload-form" id="upload-form">
        <div class="upload-grid">
          <div class="upload-row file">
            <label for="upload-sus">谱面文件（SUS / JSON，必填）</label>
            <input id="upload-sus" type="file" accept=".sus,.json,text/plain,application/json" required />
          </div>
          <div class="upload-row file">
            <label for="upload-bgm">BGM（可选）</label>
            <input id="upload-bgm" type="file" accept="audio/*,.mp3,.ogg,.wav,.m4a,.aac,.flac" />
          </div>
          <div class="upload-row file">
            <label for="upload-cover">曲绘（可选）</label>
            <input id="upload-cover" type="file" accept="image/*" />
          </div>
          <div class="upload-row">
            <label for="upload-offset">offset(ms)</label>
            <input id="upload-offset" type="text" inputmode="decimal" placeholder="例如 9000" />
          </div>
          <div class="upload-row">
            <label for="upload-diff">难度</label>
            <select id="upload-diff">
              <option value="0">EASY</option>
              <option value="1">NORMAL</option>
              <option value="2">HARD</option>
              <option value="3">EXPERT</option>
              <option value="4" selected>MASTER</option>
              <option value="5">APPEND</option>
            </select>
          </div>
          <div class="upload-row wide">
            <label for="upload-title">曲名</label>
            <input id="upload-title" type="text" />
          </div>
          <div class="upload-row">
            <label for="upload-lyricist">作词</label>
            <input id="upload-lyricist" type="text" />
          </div>
          <div class="upload-row">
            <label for="upload-composer">作曲</label>
            <input id="upload-composer" type="text" />
          </div>
          <div class="upload-row">
            <label for="upload-arranger">编曲</label>
            <input id="upload-arranger" type="text" />
          </div>
          <div class="upload-row">
            <label for="upload-vocal">演唱</label>
            <input id="upload-vocal" type="text" />
          </div>
          <div class="upload-row wide">
            <label class="upload-toggle">
              <input id="upload-custom-score-info" type="checkbox" checked />
              <span>开场显示自制谱图标和谱面信息</span>
            </label>
          </div>
          <div class="upload-row">
            <label for="upload-score-title">谱面标题</label>
            <input id="upload-score-title" type="text" placeholder="默认使用曲名" />
          </div>
          <div class="upload-row">
            <label for="upload-score-creator">谱面作者</label>
            <input id="upload-score-creator" type="text" />
          </div>
          <div class="upload-row wide">
            <label class="upload-toggle">
              <input id="upload-show-lock" type="checkbox" checked />
              <span>全屏显示锁屏组件（录屏建议关闭）</span>
            </label>
          </div>
        </div>
        <div class="upload-error" id="upload-error"></div>
        <div class="upload-actions">
          <a href="/preview">仅打开预览页</a>
          <button id="upload-submit" type="submit">开始预览</button>
        </div>
      </form>
    </section>
  `,"/upload");const e=l.querySelector("#upload-form"),o=l.querySelector("#upload-sus"),r=l.querySelector("#upload-bgm"),c=l.querySelector("#upload-cover"),t=l.querySelector("#upload-offset"),a=l.querySelector("#upload-diff"),i=l.querySelector("#upload-title"),n=l.querySelector("#upload-lyricist"),b=l.querySelector("#upload-composer"),d=l.querySelector("#upload-arranger"),u=l.querySelector("#upload-vocal"),f=l.querySelector("#upload-custom-score-info"),s=l.querySelector("#upload-score-title"),h=l.querySelector("#upload-score-creator"),p=l.querySelector("#upload-show-lock"),x=l.querySelector("#upload-error"),S=l.querySelector("#upload-submit");e.addEventListener("submit",async M=>{M.preventDefault();const w=o.files?.[0];if(!w){x.textContent="请选择 SUS 或 JSON 谱面文件。";return}x.textContent="",S.disabled=!0,S.textContent="正在进入预览…";const I={susFile:w,scoreFormat:w.name.toLowerCase().endsWith(".json")?"custom-score-json":"sus",bgmFile:r.files?.[0]??null,coverFile:c.files?.[0]??null,rawOffsetMs:B(t),title:m(i),lyricist:m(n),composer:m(b),arranger:m(d),vocal:m(u),difficulty:a.value.trim()===""?null:a.value.trim(),customScoreInfo:f.checked,scoreTitle:m(s),scoreCreator:m(h),showLockControlsButton:p.checked};history.pushState({},"","/preview"),await N(I)})}function K(){document.title="PJSK谱面在线预览 | 关于",y(`
    <section class="preview-about">
      <h1>关于本项目</h1>
      <p>本项目是一个 Project SEKAI 风格的 SUS 预览器 Web 移植，包含谱面预览、HUD 与开场信息显示。</p>
      <p>开发者：<a href="https://space.bilibili.com/622551112" target="_blank" rel="noreferrer">綿菓子ウニ</a> ｜ 项目仓库：<a href="https://github.com/watagashi-uni/sekai-mmw-preview-web" target="_blank" rel="noreferrer">watagashi-uni/sekai-mmw-preview-web</a></p>
      <h2>引用与致谢</h2>
      <ul class="about-list">
        <li><a href="https://github.com/crash5band/MikuMikuWorld" target="_blank" rel="noreferrer">crash5band/MikuMikuWorld</a>（MIT）</li>
        <li><a href="https://github.com/crash5band/MikuMikuWorld/blob/master/LICENSE" target="_blank" rel="noreferrer">MikuMikuWorld MIT License</a></li>
        <li><a href="https://github.com/TootieJin/pjsekai-overlay-APPEND" target="_blank" rel="noreferrer">TootieJin/pjsekai-overlay-APPEND</a>（AGPL）</li>
      </ul>
    </section>
  `,"/about")}async function F(){const e=new URL(window.location.href),o=L(e.pathname);if(o==="/preview"||U(e)){document.title="PJSK谱面在线预览 | 预览页",o!=="/preview"&&history.replaceState({},"",`/preview${e.search}${e.hash}`),await N();return}if(o==="/upload"){$();return}if(o==="/about"){K();return}J()}F();export{_};
