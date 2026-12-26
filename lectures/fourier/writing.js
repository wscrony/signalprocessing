// Students can choose to pause on the paper prompt before its solution is visible.
(() => {
  const panel = document.currentScript.parentNode.querySelector('.guide-panel');
  const parent = panel?.closest('[class*="st-key-walkthrough-"]');
  const prompts = Array.from(panel?.querySelectorAll('[data-write]') ?? []);
  if (!parent || !prompts.length) return;
  const times = prompts.map(row => Number(row.dataset.time));
  const answers = prompts.map(row => Number(row.nextElementSibling.dataset.time));
  function attach() {
    if (!panel.isConnected) return;
    const video = parent.querySelector('video');
    const toggle = parent.querySelector('[data-stop]');
    const start = parent.querySelector('[data-write-next]');
    if (!video || !toggle || !start || !video.parentNode.guideControls) {
      requestAnimationFrame(attach);
      return;
    }
    const {signal} = video.parentNode.guideControls;
    let pausedAt = -1;
    const after = t => times.findIndex(s => s > t + .2);
    const sync = () => {
      const t = video.currentTime;
      const next = after(t);
      const on = times.findIndex((s,i) => t >= s && t < answers[i]);
      start.textContent = on >= 0 ? '이 칸 풀이 듣기' : next > 0 ? '다음 빈칸' : '필기 시작';
      if (on < 0) pausedAt = -1;
      if (toggle.checked && on >= 0 && pausedAt !== on && !video.seeking && !video.paused) {
        pausedAt = on;
        video.pause();
      }
    };
    for (const event of ['play','timeupdate','seeked']) video.addEventListener(event,sync,{signal});
    toggle.addEventListener('change',sync,{signal});
    start.addEventListener('click', () => {
      const t = video.currentTime;
      const on = times.findIndex((s,i) => t >= s && t < answers[i]);
      const next = after(t);
      const target = on >= 0 ? prompts[on].nextElementSibling : prompts[Math.max(0,next)];
      target.click();
    },{signal});
    sync();
  }
  attach();
})();
