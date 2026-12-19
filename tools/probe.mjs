// Read-only live integration check. Never prints URLs, tokens or BPM values.
import { readFileSync } from 'node:fs';
const config = readFileSync(new URL('../addon/Modules/HypeRate/config.lua', import.meta.url), 'utf8');
const token = config.match(/apiKey\s*=\s*"([^"]+)"/)[1];
const id = process.argv[2];
if (!id || !/^[A-Za-z0-9_-]{1,64}$/.test(id)) throw new Error('Provide a HypeRate ID');
const legacy = process.argv[3] === 'legacy';
const path = legacy ? '/socket/websocket' : `/ws/${encodeURIComponent(id)}`;
const ws = new WebSocket(`wss://app.hyperate.io${path}?token=${encodeURIComponent(token)}`);
let readings = 0;
let done = false;
let heartbeat;
const finish = () => {
    if (done) return;
    done = true;
    clearInterval(heartbeat);
    console.log(`readings received: ${readings}`);
    if (ws.readyState === WebSocket.OPEN) ws.close();
    setTimeout(() => process.exit(readings ? 0 : 1), 300);
};
const seconds = Math.max(5, Math.min(60, Number(process.argv[4]) || 20));
const timeout = setTimeout(finish, seconds * 1000);
ws.onopen = () => {
    console.log('socket open');
    ws.send(JSON.stringify({topic:`hr:${id}`,event:'phx_join',payload:{},ref:'1'}));
    const ping = () => {
        if (ws.readyState !== WebSocket.OPEN) return;
        ws.send(JSON.stringify(legacy
            ? {topic:'phoenix',event:'heartbeat',payload:{},ref:'hb'}
            : {event:'ping',payload:{timestamp:Date.now()}}));
    };
    ping();
    heartbeat = setInterval(ping, legacy ? 10000 : 15000);
};
ws.onmessage = ({data}) => {
    let m; try {m=JSON.parse(data);} catch {return;}
    console.log('event:',m.event,'status:',m.payload?.status ?? '',
        'channel matches:',m.topic === `hr:${id}`,
        'payload keys:',Object.keys(m.payload ?? {}).join(','), 'top-level keys:',Object.keys(m).join(','));
    if(m.event === 'hr_update' && Number.isFinite(Number(m.payload?.hr))) {
        readings++; if(readings === 3) { clearTimeout(timeout); finish(); }
    }
};
ws.onerror = (e) => { console.log('connection failed:', String(e.error?.message ?? 'unknown').replaceAll(token, '[token]')); clearTimeout(timeout); finish(); };
ws.onclose = ({code}) => console.log('socket closed:',code);
