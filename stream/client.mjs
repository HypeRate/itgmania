import { validBPM } from './history.mjs';

// Small browser adapter for the same read-only protocol as the Lua add-on.
export class HypeRateClient {
  constructor({ now, socket, onReading, onStatus }) {
    Object.assign(this, { now, socketFactory: socket, onReading, onStatus });
    this.generation = 0;
    this.config = { id: '', apiKey: '' };
    this.attempts = 0;
    this.nextAttempt = 0;
    this.status('setup');
  }
  status(value) { this.state = value; this.onStatus(value); }
  configure(config) {
    const id = /^[A-Za-z0-9_-]{1,64}$/.test(config.id ?? '') ? config.id : '';
    const apiKey = typeof config.apiKey === 'string' ? config.apiKey : '';
    if (id === this.config.id && apiKey === this.config.apiKey) return false;
    this.close();
    this.config = { id, apiKey };
    this.attempts = 0; this.nextAttempt = 0;
    this.status(id && apiKey ? 'connecting' : 'setup');
    return true;
  }
  close() {
    ++this.generation;
    const socket = this.socket;
    this.socket = null;
    this.open = false;
    this.joined = false;
    this.lastReading = null;
    if (socket) { try { socket.close(); } catch {} }
  }
  stop() { this.close(); this.status('offline'); }
  retry(state = 'offline') {
    this.close();
    this.nextAttempt = this.now() + Math.min(2 ** ++this.attempts, 30) * 1000;
    this.attempts = Math.min(this.attempts, 5);
    this.status(state);
  }
  send(message) {
    try { this.socket.send(JSON.stringify(message)); return true; }
    catch { this.retry(); return false; }
  }
  connect() {
    const { id, apiKey } = this.config;
    const generation = ++this.generation;
    this.started = this.now();
    this.status('connecting');
    try {
      const ws = this.socketFactory(`wss://app.hyperate.io/ws/${encodeURIComponent(id)}?token=${encodeURIComponent(apiKey)}`);
      this.socket = ws;
      ws.onopen = () => {
        if (generation !== this.generation) return;
        this.open = true;
        this.lastMessage = this.lastPing = this.now();
        this.status('joining');
        this.send({ topic: `hr:${id}`, event: 'phx_join', payload: {}, ref: '1' });
      };
      ws.onmessage = event => {
        if (generation !== this.generation) return;
        let data; try { data = JSON.parse(event.data); } catch { return; }
        if (!data || typeof data !== 'object') return;
        this.lastMessage = this.now();
        if (data.topic !== `hr:${id}`) return;
        if (data.event === 'phx_reply' && String(data.ref) === '1') {
          if (data.payload?.status !== 'ok') { this.retry('rejected'); return; }
          this.joined = true; this.attempts = 0;
          this.status(this.lastReading === null ? 'waiting' : 'live');
        } else if (data.event === 'hr_update' && validBPM(data.payload?.hr)) {
          this.joined = true; this.attempts = 0;
          this.lastReading = this.now();
          this.onReading(Number(data.payload.hr), this.lastReading);
          this.status('live');
        } else if (data.event === 'phx_error' || data.event === 'phx_close') this.retry();
      };
      ws.onerror = ws.onclose = () => { if (generation === this.generation) this.retry(); };
    } catch { this.retry(); }
  }
  tick() {
    if (!this.config.id || !this.config.apiKey) return;
    const now = this.now();
    if (!this.socket) { if (now >= this.nextAttempt) this.connect(); return; }
    if (!this.joined && now - this.started >= 12_000) { this.retry(); return; }
    if (this.open && now - this.lastMessage >= 45_000) { this.retry(); return; }
    if (this.open && now - this.lastPing >= 15_000) {
      this.lastPing = now;
      this.send({ event: 'ping', payload: { timestamp: Date.now() } });
    }
    if (this.lastReading !== null && now - this.lastReading >= 15_000) this.status('stale');
  }
}
