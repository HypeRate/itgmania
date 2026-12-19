import { PulseHistory, graph } from './history.mjs';
import { HypeRateClient } from './client.mjs';

const $ = id => document.getElementById(id);
const history = new PulseHistory();
const now = () => performance.now();
const demo = location.pathname === '/preview';
let state = 'connecting', configError = false, configPending = false, previousID = null;
const names = {setup:'ENTER ID IN-GAME',connecting:'CONNECTING …',joining:'JOINING …',
  waiting:'WAITING FOR PULSE',live:'LIVE',stale:'NO RECENT PULSE',offline:'OFFLINE',rejected:'ACCESS REJECTED'};
const client = new HypeRateClient({ now, socket: url => new WebSocket(url),
  onReading: (bpm, time) => history.add(bpm, time), onStatus: value => { state = value; } });

function render() {
  const time = now(), view = history.view(time);
  const live = state === 'live' && view.bpm !== null;
  $('band').dataset.state = live ? 'live' : state;
  $('status').textContent = demo ? 'SAMPLE' : configError ? 'STARTER OFFLINE' : names[state];
  $('bpm').textContent = live ? view.bpm : '—';
  $('delta').textContent = live && view.delta !== null
    ? `${view.delta > 0 ? '↗ +' : view.delta < 0 ? '↘ −' : '→ '}${Math.abs(view.delta)} bpm` : '—';
  $('delta-note').textContent = live && view.delta === null ? 'COLLECTING BASELINE · 30 S' : 'CHANGE · 30 S';
  const plot = graph(view.samples, time);
  $('line').setAttribute('d', plot.path);
  const point = plot.points.at(-1);
  $('last-point').setAttribute('visibility', point ? 'visible' : 'hidden');
  if (point) { $('last-point').setAttribute('cx', point.x); $('last-point').setAttribute('cy', point.y); }
  $('range').textContent = plot.low === null ? '—' : `${plot.low}–${plot.high} bpm`;
  $('hint').textContent = demo ? 'Sample data only · no live connection'
    : configError ? 'Open HypeRate and start the OBS pulse band'
    : state === 'setup' ? 'Enter your ID in-game with F8'
    : state === 'live' ? 'Heart-rate trend · scale adjusts automatically'
    : state === 'stale' ? 'No new measurement for 15 seconds'
    : state === 'rejected' ? 'HypeRate access was rejected'
    : state === 'offline' ? 'Reconnecting automatically'
    : 'Keep your HypeRate app/device broadcasting';
}

async function configure() {
  if (configPending) return;
  configPending = true;
  try {
    const response = await fetch('/session', { cache: 'no-store' });
    if (!response.ok) throw new Error('Unavailable');
    const config = await response.json();
    configError = false;
    if (previousID !== config.id) { history.clear(); previousID = config.id; }
    client.configure(config);
  } catch {
    configError = true;
    // Stopping the desktop server also stops live reception in an open source.
    client.configure({ id: '', apiKey: '' });
    history.clear();
    previousID = null;
  }
  finally { configPending = false; }
}

function resize() {
  const scale = Math.min(innerWidth / 1080, innerHeight / 360);
  $('band').style.transform = `translate(${(innerWidth - 1080 * scale) / 2}px,${(innerHeight - 360 * scale) / 2}px) scale(${scale})`;
}
addEventListener('resize', resize); resize();
let tickTimer, configTimer;
if (demo) {
  $('demo').hidden = false;
  // This route is explicitly labelled and never connects to HypeRate.
  const start = now();
  for (let second = -60; second <= 0; second++) history.add(Math.round(100 + (second + 60) * .9 + Math.sin(second / 4) * 3), start + second * 1000);
  state = 'live';
  tickTimer = setInterval(() => {
    const seconds = (now() - start) / 1000;
    history.add(Math.round(154 + Math.sin(seconds / 7) * 6), now()); render();
  }, 1000);
} else {
  configure();
  configTimer = setInterval(configure, 3000);
  tickTimer = setInterval(() => { client.tick(); render(); }, 250);
}
render();
addEventListener('pagehide', () => { clearInterval(tickTimer); clearInterval(configTimer); client.stop(); });
// OBS/browser history restoration can revive a page whose timers were stopped.
addEventListener('pageshow', event => { if (event.persisted) location.reload(); });
