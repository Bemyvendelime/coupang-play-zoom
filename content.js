// 쿠팡플레이 와이드 맞춤 — 재생 화면(/play/...)의 video 를 화면 폭에 맞게 확대한다.
//
// 자동 배율 = (영상이 놓인 상자의 가로세로 비) ÷ (영상 자체의 가로세로 비)
//   예) 3440x1440 전체화면(2.389) ÷ 16:9 영상(1.778) = 1.34
// 창이 16:9 보다 넓지 않으면 자동 배율은 1 이라 아무것도 바꾸지 않는다.
//
// 단축키 (재생 화면에서만)
//   Alt+W      켜기 / 끄기
//   Alt+↑, ↓   배율 0.05 씩 올리기 / 내리기 (수동 배율로 바뀜)
//   Alt+0      자동 배율로 되돌리기
(() => {
  'use strict';
  if (window.__cpzLoaded) return;
  window.__cpzLoaded = true;

  const STEP = 0.05;
  const MIN = 1;
  const MAX = 2.5;
  const DEFAULTS = { on: true, manual: null };

  const state = { ...DEFAULTS };
  const root = document.documentElement;

  // 확장이 다시 로드되면 옛 스크립트의 chrome.* 호출이 예외를 던진다. 그때는 조용히 넘어간다.
  const storage = (() => {
    try {
      return chrome.storage.local;
    } catch (e) {
      return null;
    }
  })();

  const isPlayPage = () => location.pathname.startsWith('/play/');

  function mainVideo() {
    let best = null;
    let bestArea = 0;
    for (const v of document.querySelectorAll('video')) {
      const area = v.offsetWidth * v.offsetHeight;
      if (area > bestArea) {
        best = v;
        bestArea = area;
      }
    }
    return best;
  }

  function autoScale() {
    const v = mainVideo();
    if (!v || !v.videoWidth || !v.videoHeight || !v.offsetWidth || !v.offsetHeight) return 1;
    const ratio = v.offsetWidth / v.offsetHeight / (v.videoWidth / v.videoHeight);
    return ratio > 1.01 ? Math.min(ratio, MAX) : 1;
  }

  const clamp = (n) => Math.min(MAX, Math.max(MIN, n));
  const effective = () => (state.manual == null ? autoScale() : clamp(state.manual));

  function apply() {
    const active = state.on && isPlayPage();
    const scale = active ? effective() : 1;
    root.style.setProperty('--cpz', scale.toFixed(4));
    root.classList.toggle('cpz-on', active && scale > 1.001);
    return scale;
  }

  function save() {
    if (!storage) return;
    try {
      storage.set({ on: state.on, manual: state.manual });
    } catch (e) {
      /* 확장이 다시 로드됨 */
    }
  }

  let toastTimer = 0;
  function toast(text) {
    let el = document.getElementById('cpz-toast');
    if (!el) {
      el = document.createElement('div');
      el.id = 'cpz-toast';
    }
    // 전체화면에서는 전체화면이 된 요소(#playerPage) 안에 있어야 보인다.
    let host = document.fullscreenElement;
    if (!host || host.tagName === 'VIDEO') host = document.body || root;
    if (el.parentNode !== host) host.appendChild(el);
    el.textContent = text;
    el.classList.add('cpz-show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => el.classList.remove('cpz-show'), 1500);
  }

  const label = (scale) =>
    `${scale.toFixed(2)}배 · ${state.manual == null ? '자동' : '수동'}`;

  function onKey(e) {
    if (!e.altKey || e.ctrlKey || e.metaKey || e.shiftKey) return;
    if (!isPlayPage()) return;
    const t = e.target;
    if (t && (t.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName))) return;

    let message;
    switch (e.code) {
      case 'KeyW':
        state.on = !state.on;
        message = state.on ? null : '와이드 맞춤 끔';
        break;
      case 'ArrowUp':
      case 'ArrowDown': {
        const dir = e.code === 'ArrowUp' ? 1 : -1;
        const next = Math.round((effective() + dir * STEP) / STEP) * STEP;
        state.manual = clamp(Number(next.toFixed(2)));
        state.on = true;
        break;
      }
      case 'Digit0':
      case 'Numpad0':
        state.manual = null;
        state.on = true;
        break;
      default:
        return;
    }
    // 플레이어의 방향키(음량 등) 처리로 넘어가지 않게 여기서 끝낸다.
    e.preventDefault();
    e.stopImmediatePropagation();
    const scale = apply();
    save();
    toast(message || `와이드 맞춤 ${label(scale)}`);
  }

  window.addEventListener('keydown', onKey, true);
  window.addEventListener('resize', apply);
  document.addEventListener('fullscreenchange', apply, true);
  // loadedmetadata·resize(영상 해상도 변경)는 위로 전파되지 않아 캡처 단계에서 받는다.
  document.addEventListener('loadedmetadata', apply, true);
  document.addEventListener('resize', apply, true);
  // 페이지 이동(주소만 바뀌는 방식)과 플레이어 크기 변화는 1초마다 다시 계산해 따라간다.
  setInterval(apply, 1000);

  if (storage) {
    try {
      storage.get(DEFAULTS, (saved) => {
        Object.assign(state, saved);
        apply();
      });
      chrome.storage.onChanged.addListener((changes, area) => {
        if (area !== 'local') return;
        if (changes.on) state.on = changes.on.newValue ?? DEFAULTS.on;
        if (changes.manual) state.manual = changes.manual.newValue ?? null;
        apply();
      });
      // 팝업이 지금 배율을 물어볼 때 답한다.
      chrome.runtime.onMessage.addListener((msg, sender, reply) => {
        if (msg && msg.type === 'cpz-status') {
          reply({ playPage: isPlayPage(), scale: apply(), auto: autoScale() });
        }
      });
    } catch (e) {
      /* 확장이 다시 로드됨 */
    }
  }

  apply();
})();
