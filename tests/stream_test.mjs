import test from 'node:test';
import assert from 'node:assert/strict';
import { PulseHistory, graph, validBPM } from '../stream/history.mjs';
import { HypeRateClient } from '../stream/client.mjs';

test('delta needs 30 seconds of real observations and uses the measurement timestamp', () => {
  const h = new PulseHistory();
  for (let second = 0; second <= 29; second++) h.add(100 + second, second * 1000);
  assert.equal(h.view(29_900).delta, null);
  h.add(130, 30_000);
  assert.equal(h.view(30_000).delta, 30);
  assert.equal(h.view(32_900).delta, 30); // unchanged reading, no moving baseline
  h.add(120, 31_000);
  assert.equal(h.view(31_000).delta, 19);
  h.add(70, 32_000);
  assert.equal(h.view(32_000).delta, -32);
});

test('missing baseline is not replaced by a remote observation', () => {
  const h = new PulseHistory();
  h.add(90, 0); h.add(150, 40_000);
  assert.equal(h.view(40_000).delta, null);
  assert.equal(graph(h.samples, 40_000).path.match(/M/g).length, 2);
});

test('irregular device cadence interpolates the 30-second reference without bridging outages', () => {
  const h = new PulseHistory();
  h.add(100, 0); h.add(110, 4_000); h.add(140, 33_000);
  assert.equal(h.view(33_000).delta, 33); // target 3 s, interpolated 107.5 bpm
  h.add(150, 40_000);
  assert.equal(h.view(40_000).delta, null); // target 10 s lies in a >15 s gap
  assert.equal(graph([{bpm:100,time:0},{bpm:110,time:10_000}],10_000).path.match(/M/g).length,1);
});

test('values become stale at 15 seconds, history expires at 60 seconds', () => {
  const h = new PulseHistory(); h.add(87, 1000);
  assert.equal(h.view(15_999).bpm, 87);
  assert.equal(h.view(16_000).bpm, null);
  assert.equal(h.view(16_000).delta, null);
  assert.equal(h.view(61_001).samples.length, 0);
});

test('reject invalid readings and backward timestamps; bound memory for fast senders', () => {
  const h = new PulseHistory();
  for (const value of [null, true, {}, '', ' ', 'NaN', NaN, Infinity, 0, 301, 1.5]) {
    assert.equal(validBPM(value), false);
    assert.equal(h.add(value, 0), false);
  }
  assert.equal(h.add('87', 1000), true);
  assert.equal(h.add(90, 999), false);
  for (let time = 1000; time <= 100_000; time += 5) h.add(90, time);
  assert.ok(h.samples.length <= 61);
  h.clear(); assert.equal(h.view(100_000).bpm, null);
  assert.deepEqual(graph(h.samples, 100_000).points, []);
});

test('flat and extreme curves remain in bounds with a labelled scale', () => {
  for (const values of [[100, 100], [1, 300]]) {
    const plot = graph(values.map((bpm, i) => ({bpm, time:i * 1000})), 1000);
    assert.ok(plot.high - plot.low >= 30);
    assert.ok(plot.points.every(p => p.x >= 0 && p.x <= 360 && p.y >= 0 && p.y <= 112));
    assert.ok(plot.low <= Math.min(...values) && plot.high >= Math.max(...values));
  }
});

function fixture() {
  let time = 0; const sockets = [], readings = [], states = [];
  const client = new HypeRateClient({ now: () => time,
    socket: url => {
      assert.ok(url.startsWith('wss://app.hyperate.io/ws/'));
      const ws = {sent:[],send(data){this.sent.push(JSON.parse(data));},close(){this.closed=true;this.onclose?.();}};
      sockets.push(ws); return ws;
    }, onReading: (bpm, time) => readings.push({bpm, time}), onStatus: s => states.push(s) });
  const message = (socket, data) => socket.onmessage({data:JSON.stringify(data)});
  const join = () => { client.configure({id:'TestID', apiKey:'test-only'}); client.tick(); sockets.at(-1).onopen(); };
  return { client, sockets, readings, states, message, join, setTime(t){time=t;} };
}

test('join, matching topic and valid reading; late join reply retains Live', () => {
  const f = fixture(); f.join(); const ws = f.sockets[0];
  assert.deepEqual(ws.sent[0], {topic:'hr:TestID',event:'phx_join',payload:{},ref:'1'});
  f.message(ws, {event:'hr_update',topic:'hr:Other',payload:{hr:120}});
  f.message(ws, {event:'hr_update',topic:'hr:TestID',payload:{hr:null}});
  ws.onmessage({data:'null'}); ws.onmessage({data:'not json'});
  assert.equal(f.readings.length, 0);
  f.message(ws, {event:'hr_update',topic:'hr:TestID',payload:{hr:'120'}});
  f.message(ws, {event:'phx_reply',topic:'hr:TestID',payload:{status:'ok'},ref:'1'});
  assert.equal(f.client.state, 'live'); assert.equal(f.readings[0].bpm,120);
});

test('keepalive at 15 seconds and stale status without inventing new samples', () => {
  const f = fixture(); f.join(); const ws = f.sockets[0];
  f.message(ws, {event:'hr_update',topic:'hr:TestID',payload:{hr:120}});
  f.setTime(15_000); f.client.tick();
  assert.equal(ws.sent[1].event, 'ping');
  assert.equal(f.client.state, 'stale'); assert.equal(f.readings.length, 1);
  f.setTime(45_000); f.client.tick(); assert.equal(f.client.state,'offline');
});

test('ID changes invalidate old callbacks and close the previous socket', () => {
  const f = fixture(); f.join(); const old = f.sockets[0];
  f.client.configure({id:'NewID',apiKey:'test-only'});
  f.message(old, {event:'hr_update',topic:'hr:TestID',payload:{hr:120}});
  assert.equal(old.closed,true); assert.equal(f.readings.length,0);
  f.client.tick(); assert.equal(f.sockets.length,2);
  f.client.configure({id:'',apiKey:'test-only'}); f.client.tick();
  assert.equal(f.client.state,'setup'); assert.equal(f.sockets.length,2);
});

test('reconnect after rejection, join timeout, and transport failure with backoff', () => {
  const f = fixture(); f.join();
  f.message(f.sockets[0],{event:'phx_reply',topic:'hr:TestID',payload:{status:'error'},ref:'1'});
  assert.equal(f.client.state,'rejected');
  f.setTime(1999); f.client.tick(); assert.equal(f.sockets.length,1);
  f.setTime(2000); f.client.tick(); assert.equal(f.sockets.length,2);
  f.setTime(14_000); f.client.tick(); assert.equal(f.client.state,'offline');
  f.setTime(18_000); f.client.tick(); assert.equal(f.sockets.length,3);
  f.sockets[2].onerror(); assert.equal(f.client.state,'offline');
});
