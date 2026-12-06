// 팝업은 chrome.storage.local 만 바꾼다. 재생 화면의 content.js 가 그 변화를 받아 바로 적용한다.
const DEFAULTS = { on: true, manual: null };
const $ = (id) => document.getElementById(id);

function render(state) {
  $('on').checked = state.on;
  $('auto').checked = state.manual == null;
  $('manual').checked = state.manual != null;
  const scale = state.manual == null ? Number($('scale').value) : state.manual;
  $('scale').value = scale;
  $('scale').disabled = state.manual == null;
  $('value').textContent = `${Number(scale).toFixed(2)}배`;
}

function showStatus() {
  chrome.tabs.query({ active: true, currentWindow: true }, (tabs) => {
    if (!tabs[0]) return;
    chrome.tabs.sendMessage(tabs[0].id, { type: 'cpz-status' }, (res) => {
      if (chrome.runtime.lastError || !res) return; // 쿠팡플레이 탭이 아님
      $('status').textContent = res.playPage
        ? `지금 ${res.scale.toFixed(2)}배 (자동 계산값 ${res.auto.toFixed(2)}배)`
        : '재생 화면이 아니라서 쉬는 중입니다.';
    });
  });
}

chrome.storage.local.get(DEFAULTS, (state) => {
  render(state);
  showStatus();

  const update = (patch) => {
    Object.assign(state, patch);
    chrome.storage.local.set(state, () => setTimeout(showStatus, 150));
    render(state);
  };

  $('on').addEventListener('change', (e) => update({ on: e.target.checked }));
  $('auto').addEventListener('change', () => update({ manual: null }));
  $('manual').addEventListener('change', () => update({ manual: Number($('scale').value), on: true }));
  $('scale').addEventListener('input', (e) => update({ manual: Number(e.target.value), on: true }));
});
