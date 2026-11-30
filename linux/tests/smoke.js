const $ = (s) => document.querySelector(s);
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
async function until(fn, label) {
  for (let i = 0; i < 400; i++) {
    const result = fn();
    if (result) {
      window.webkit.messageHandlers.trace.postMessage(label);
      return result;
    }
    await wait(40);
  }
  throw Error(
    label +
      ' ' +
      location.href +
      ' ' +
      JSON.stringify({
        audio: $('audio')?.currentSrc,
        paused: $('audio')?.paused,
        ready: $('audio')?.readyState,
        error: $('audio')?.error?.message,
        page: location.hash,
      }),
  );
}
const setInput = (el, v) => {
  Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set.call(
    el,
    v,
  );
  el.dispatchEvent(new Event('input', { bubbles: true }));
};
const openSearch = await until(
  () => $('button.pointer-events-auto'),
  'sidebar',
);
if (!openSearch.innerText.includes('Ctrl+K')) throw Error('platform key');
await wait(900);
function clickElement(el) {
  const rect = el.getBoundingClientRect();
  window.webkit.messageHandlers.nativeTest.postMessage(
    'click:' + (rect.x + rect.width / 2) + ':' + (rect.y + rect.height / 2),
  );
}
clickElement(openSearch);
const field = () => document.querySelector('[role=dialog] input');
await until(field, 'mouse opens');
function visible() {
  const el = field();
  if (!el) return false;
  const r = el.getBoundingClientRect();
  return (
    r.height > 0 &&
    document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2) === el
  );
}
await until(visible, 'search input is visible and hit-testable');
window.webkit.messageHandlers.nativeTest.postMessage('Ctrl+k');
await until(() => !field(), 'Ctrl+K closes');
window.webkit.messageHandlers.nativeTest.postMessage('Ctrl+k');
await until(visible, 'Ctrl+K opens visible input');
setInput(field(), '秋天');
const results = () => [...document.querySelectorAll('.music-search-track')];
await until(() => results().length === 3, 'three recordings');
async function snapshot(name) {
  await wait(700);
  window.webkit.messageHandlers.nativeTest.postMessage(name);
  await until(() => window.captured === name, name + ' captured');
}
await snapshot('search');
field().dispatchEvent(
  new KeyboardEvent('keydown', {
    key: 'Enter',
    isComposing: true,
    bubbles: true,
  }),
);
await wait(100);
if (!visible()) throw Error('IME committed a recording prematurely');
clickElement(results().find((x) => x.textContent.includes('你好，郑州')));
await until(
  () => $('.np-open')?.textContent.includes('秋天的老狼'),
  'selected recording',
);
$('.np-open').click();
await until(() => $('#np-title')?.textContent === '秋天的老狼', 'now playing');
await until(
  () => document.querySelectorAll('.np-lines p').length >= 2,
  'live matching lyrics',
);
await until(() => $('audio').currentTime > 0, 'real stream advances');
const range = $('.np-timeline input');
setInput(range, '60');
await until(
  () => $('audio').currentTime >= 59 && $('.np-lines p[aria-current]'),
  'seek and synced lyrics',
);
await until(() => $('.np-record img')?.naturalWidth, 'album art');
await snapshot('now-playing');
window.webkit.messageHandlers.nativeTest.postMessage('Pause');
await until(() => $('audio').paused, 'MPRIS pause');
$('.lib-sidebar a').click();
const tracks = () =>
  [...document.querySelectorAll('.lib-track')].map((x) => x.innerText);
await until(() => tracks().length === 10, 'daily ten');
const before = tracks().join();
$('.lib-toolbar .lib-secondary').click();
await until(
  () => tracks().length === 10 && before !== tracks().join(),
  'refresh',
);
$('.lib-row .lib-actions button').click();
$('.lib-row .lib-actions button:nth-child(2)').click();
(
  await until(
    () =>
      [...document.querySelectorAll('dialog button')].find((x) =>
        x.textContent.includes('新建歌单并加入'),
      ),
    'new playlist',
  )
).click();
setInput(await until(() => $('dialog input'), 'name'), '云端测试');
$('dialog button[type=submit]').click();
await until(() => !$('dialog'), 'playlist saved');
const saved = JSON.parse(localStorage.getItem('lizhi.library.v1'));
if (saved.liked.length !== 1 || saved.playlists[0].tracks.length !== 1)
  throw Error('library persistence');
