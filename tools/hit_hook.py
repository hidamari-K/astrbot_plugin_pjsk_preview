"""hook WASM 音效触发入口，导出与谱面完全同步的事件表。

注入到页面 init_script。导出 window.__mmwHitLog()：
  [{name, t(谱面绝对时间), wall(performance.now ms), gain}]
混音时用 wall 相对第一个事件的差值作为视频时间，保证与画面帧同步。
"""

HOOK_JS = r"""
(() => {
  window.__mmwHitLog = [];
  window.__mmwHookReady = false;
  window.__mmwRecStart = null;   // 录制开始时刻，由渲染脚本设置
  const timer = setInterval(() => {
    const pl = window.__mmwPlayer;
    const M = pl && pl.module;
    const a = M && M.__mmwAudio;
    if (!a || typeof a.trigger !== 'function' || a.__hooked) return;
    const orig = a.trigger.bind(a);
    a.trigger = function (name, gain, delaySec, offsetSec) {
      try {
        const t = a.getCurrentTimeSec ? a.getCurrentTimeSec() : null;
        window.__mmwHitLog.push({
          name: String(name), t: t, offset: Number(offsetSec) || 0,
          gain: Number(gain) || 0, wall: performance.now(),
        });
      } catch (e) {}
      return orig(name, gain, delaySec, offsetSec);
    };
    a.__hooked = true;
    window.__mmwHookReady = true;
    clearInterval(timer);
  }, 30);
})();
"""
