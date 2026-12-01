// Dùng: node tests/pixel_diff_test.mjs
// Khung chữ web hẹp hơn khung design và căn giữa (tiêu đề h1 240 so với 358, login 2026-11-30): trước đây cắt ảnh neo
// mép trái nên tràn khỏi ảnh chụp và báo invalid_capture; giờ neo theo căn lề chữ của web.
import assert from 'assert';
import fs from 'fs';
import os from 'os';
import path from 'path';
import { execFileSync } from 'child_process';
import { PNG } from 'pngjs';
const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'px-'));
const img = (w, h, bx, bw) => { const p = new PNG({ width: w, height: h }); p.data.fill(255);
  for (let y = 0; y < h; y++) for (let x = bx; x < bx + bw; x++) { const i = (y * w + x) * 4; p.data[i] = p.data[i + 1] = p.data[i + 2] = 0; } return PNG.sync.write(p); };
const W = (n, o) => (fs.writeFileSync(path.join(dir, n), typeof o === 'string' || Buffer.isBuffer(o) ? o : JSON.stringify(o)), path.join(dir, n));
fs.mkdirSync(path.join(dir, 'fimg'));
W('fimg/t.png', img(180, 10, 70, 40));                       // design: khung 180, chữ (khối đen 40) ở giữa
const shot = W('shot.png', img(200, 10, 80, 40));            // web: khối đen ở 80..120
const fig = W('f.json', { frame: { id: 'r', name: 'F', width: 200, height: 10 }, nodes: [
  { id: 'r', name: 'F', type: 'frame', parent: 'c', x: 0, y: 0, w: 200, h: 10 }, { id: 't', name: 'T', type: 'text', parent: 'r', x: 10, y: 0, w: 180, h: 10, text: 'あ' }] });
const dom = W('d.json', { page: { width: 200, height: 10, docHeight: 10 }, nodes: [
  { i: 0, parent: -1, tag: 'main', text: '', x: 0, y: 0, w: 200, h: 10, style: {} },
  { i: 1, parent: 0, tag: 'h1', text: 'あ', x: 80, y: 0, w: 40, h: 10, style: { textAlign: 'center' } }] });
const pairs = W('p.json', { pairs: [{ figma: 't', dom: 1, match: 'cao' }] });
const out = path.join(dir, 'px');
execFileSync('node', [new URL('../pixel_diff.mjs', import.meta.url).pathname, '--figma', fig, '--dom', dom, '--pairs', pairs, '--shot', shot, '--figma-img', path.join(dir, 'fimg'), '--out', out]);
const r = JSON.parse(fs.readFileSync(path.join(out, 'pixel.json'), 'utf8')).results[0];
assert.strictEqual(r.status, 'compared', 'khung web hẹp hơn, căn giữa: vẫn so được');
assert.strictEqual(r.strict.mismatchPixels, 0, 'chữ hai bên chồng khít khi neo theo căn giữa');
console.log('pixel_diff: ALL OK');
