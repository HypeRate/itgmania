/* Marketing demo only. Never connects to HypeRate or collects heart-rate data. */
const scenarios = {
  warmup: { start: 82, end: 109, delta: 14, min: 70, max: 120, text: 'Finding your rhythm.', description: 'Simulated heart rate gradually rising during a warm-up' },
  climb: { start: 111, end: 154, delta: 23, min: 110, max: 170, text: 'Building through the stream.', description: 'Simulated heart rate rising through a demanding stream' },
  recovery: { start: 157, end: 123, delta: -19, min: 110, max: 170, text: 'A breather after the last note.', description: 'Simulated heart rate falling during recovery' },
};
const chartLine = document.querySelector('#chart-line');
const chartFill = document.querySelector('#chart-fill');
function showScenario(key) {
  const s = scenarios[key];
  const points = Array.from({ length: 61 }, (_, i) => {
    // Two linear halves preserve the displayed 30-second change exactly.
    const middle = s.end - s.delta;
    const base = i <= 30 ? s.start + (middle - s.start) * i / 30 : middle + (s.end - middle) * (i - 30) / 30;
    const wobble = Math.sin(i * Math.PI / 10) * 2 + Math.sin(i * Math.PI / 5) * .8;
    return [i * 10, 125 - ((base + wobble - s.min) / (s.max - s.min)) * 125];
  });
  const d = points.map(([x, y], i) => `${i ? 'L' : 'M'}${x.toFixed(1)} ${y.toFixed(1)}`).join(' ');
  chartLine.setAttribute('d', d);
  chartFill.setAttribute('d', `${d} L600 125 L0 125 Z`);
  document.querySelector('#demo-bpm').textContent = s.end;
  const delta = document.querySelector('#demo-delta');
  delta.replaceChildren(document.createTextNode(`${s.delta > 0 ? '+' : '−'}${Math.abs(s.delta)} `));
  const unit = document.createElement('small'); unit.textContent = 'BPM'; delta.append(unit);
  document.querySelector('#demo-context').textContent = s.text;
  document.querySelector('#demo-range').textContent = `${s.min}–${s.max} BPM`;
  document.querySelector('#chart-title').textContent = s.description;
  document.querySelectorAll('[data-scenario]').forEach(button => button.setAttribute('aria-pressed', String(button.dataset.scenario === key)));
}
document.querySelectorAll('[data-scenario]').forEach(button => button.addEventListener('click', () => showScenario(button.dataset.scenario)));
showScenario('climb');
const platform = navigator.userAgentData?.platform || navigator.platform || '';
const recommended = /win/i.test(platform) ? 'windows' : /mac/i.test(platform) ? 'mac' : /linux/i.test(platform) && !/android/i.test(navigator.userAgent) ? 'linux' : null;
if (recommended) document.querySelector(`[data-platform="${recommended}"]`)?.setAttribute('data-recommended', 'true');
document.querySelector('#year').textContent = new Date().getFullYear();
// release.json identifies the currently verified native release. The HTML has
// explicit, working fallback links, so downloads also work without JavaScript.
fetch('release.json').then(response => { if (!response.ok) throw new Error('Release manifest unavailable'); return response.json(); }).then(release => {
  if (!/^v\d+\.\d+\.\d+(?:[-.][\w.-]+)?$/.test(release.tag)) return;
  const base = `https://github.com/HypeRate/itgmania/releases/download/${release.tag}/HypeRate-ITGmania-${release.tag}-`;
  document.querySelectorAll('.download-link').forEach(link => { if (release.assets.includes(link.dataset.asset)) link.href = base + link.dataset.asset; });
  document.querySelector('#release-version').textContent = release.tag;
}).catch(() => { /* Keep the baked-in download URLs. */ });
