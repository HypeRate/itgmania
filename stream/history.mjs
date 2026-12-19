// Measurements stay in this page's memory. Time is monotonic milliseconds.
export const STALE_MS = 15_000;
export const WINDOW_MS = 60_000;
export const GAP_MS = 15_000;

export function validBPM(value) {
  if (typeof value !== 'number' && typeof value !== 'string') return false;
  const bpm = Number(value);
  return Number.isInteger(bpm) && bpm >= 1 && bpm <= 300;
}

export class PulseHistory {
  constructor() { this.clear(); }
  clear() { this.samples = []; this.latest = null; }
  prune(now) {
    this.samples = this.samples.filter(s => now - s.time <= WINDOW_MS);
  }
  add(value, time) {
    if (!validBPM(value) || !Number.isFinite(time)) return false;
    if (this.latest && time < this.latest.time) return false;
    this.latest = { bpm: Number(value), time };
    // At most one plotted sample per second, keeping the most recent reading.
    const last = this.samples.at(-1);
    if (last && Math.floor(last.time / 1000) === Math.floor(time / 1000)) {
      this.samples[this.samples.length - 1] = this.latest;
    } else this.samples.push(this.latest);
    this.prune(time);
    return true;
  }
  view(now) {
    this.prune(now);
    const current = this.latest && now - this.latest.time < STALE_MS ? this.latest : null;
    // Compare at exactly 30 s before the current measurement. Devices need not
    // publish every second: interpolate only between two actual observations,
    // never extrapolate during warm-up or across a stale-data gap.
    const target = current ? current.time - 30_000 : -Infinity;
    const baseline = this.samples.findLast(s => s.time <= target);
    const after = this.samples.find(s => s.time >= target);
    let delta = null;
    if (current && baseline && after && after.time - baseline.time <= GAP_MS) {
      const ratio = after.time === baseline.time ? 0 : (target - baseline.time) / (after.time - baseline.time);
      delta = Math.round(current.bpm - (baseline.bpm + ratio * (after.bpm - baseline.bpm)));
    }
    return { bpm: current?.bpm ?? null, delta,
      samples: this.samples, age: this.latest ? now - this.latest.time : null };
  }
}

export function graph(samples, now, width = 360, height = 112) {
  const visible = samples.filter(s => now - s.time >= 0 && now - s.time <= WINDOW_MS);
  if (!visible.length) return { path: '', points: [], low: null, high: null };
  const values = visible.map(s => s.bpm);
  const low = Math.max(0, Math.floor((Math.min(...values) - 5) / 10) * 10);
  const high = Math.max(low + 30, Math.ceil((Math.max(...values) + 5) / 10) * 10);
  const points = visible.map(s => ({
    x: 3 + (1 - (now - s.time) / WINDOW_MS) * (width - 6),
    y: height - 3 - (s.bpm - low) / (high - low) * (height - 6), time: s.time,
  }));
  let path = '';
  points.forEach((point, i) => {
    const move = i === 0 || point.time - points[i - 1].time > GAP_MS;
    path += `${move ? 'M' : 'L'}${point.x.toFixed(2)},${point.y.toFixed(2)} `;
  });
  return { path: path.trim(), points, low, high };
}
