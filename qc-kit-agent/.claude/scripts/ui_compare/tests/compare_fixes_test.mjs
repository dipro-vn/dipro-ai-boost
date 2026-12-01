// Dùng: node tests/compare_fixes_test.mjs
// Kiểm các lỗi báo nhầm đã sửa (thấy trên màn login, 2026-11-30): vị trí khung gốc, chữ có link bên trong,
// màu chuyển sắc, viền trong suốt, màu chữ gợi ý của ô nhập trống, chữ trộn nhiều màu.
import assert from 'assert';
import fs from 'fs';
import os from 'os';
import path from 'path';
import { execFileSync, spawnSync } from 'child_process';
const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'cmp-'));
const W = (n, o) => (fs.writeFileSync(path.join(dir, n), JSON.stringify(o)), path.join(dir, n));
const S = (o = {}) => ({ color: 'rgb(0, 0, 0)', bg: 'rgba(0, 0, 0, 0)', fontSize: 14, lineHeight: 20, fontWeight: 400, fontFamily: 'Noto Sans JP',
  padding: [0, 0, 0, 0], radius: 0, borderWidth: 0, borderColor: 'rgb(0, 0, 0)', opacity: 1, ...o });
const fig = W('f.json', { frame: { id: 'root', name: 'Frame', width: 400, height: 300 }, nodes: [
  { id: 'root', name: 'Frame', type: 'frame', parent: 'canvas', x: 1974, y: 736, w: 400, h: 300, styleFetched: true, style: { bg: '#ffffff' } },
  { id: 'row', name: 'row', type: 'text', parent: 'root', x: 0, y: 0, w: 400, h: 20, text: '方はこちら', styleFetched: true,
    style: { color: '#111827', fontSize: 14, fontWeight: 400, segments: [{ text: '方は', fill: '#111827' }, { text: 'こちら', fill: 'GRADIENT_LINEAR' }] } },
  { id: 'btn', name: 'Button', type: 'frame', parent: 'root', x: 0, y: 40, w: 400, h: 44, styleFetched: true, style: { bgGradient: true, radius: 8 } },
  { id: 'inp', name: 'Input', type: 'frame', parent: 'root', x: 0, y: 100, w: 400, h: 44, styleFetched: true,
    style: { bg: '#ffffff', borderWidth: 1, borderColor: '#eaecf0', radius: 10 } },
  { id: 'ph', name: 'placeholder', type: 'text', parent: 'inp', x: 16, y: 11, w: 300, h: 21, text: 'example', styleFetched: true, style: { color: '#98a2b3', fontSize: 14, fontWeight: 400 } },
] });
const dom = W('d.json', { page: { width: 400, height: 300, docHeight: 300 }, nodes: [
  { i: 0, parent: -1, tag: 'main', text: '', x: 0, y: 0, w: 400, h: 300, style: S({ bg: 'rgb(255, 255, 255)' }) },
  { i: 1, parent: 0, tag: 'p', text: '方は', x: 0, y: 0, w: 400, h: 20, style: S({ color: 'rgb(102, 112, 133)' }) },
  { i: 2, parent: 1, tag: 'a', text: 'こちら', x: 300, y: 0, w: 42, h: 20, style: S({ fontWeight: 700 }) },
  { i: 3, parent: 0, tag: 'button', text: '', x: 0, y: 40, w: 400, h: 44, style: S({ bg: 'rgb(246, 61, 104)', bgGradient: true, radius: 8, borderWidth: 1, borderColor: 'rgba(0, 0, 0, 0)' }) },
  { i: 4, parent: 0, tag: 'input', text: '', attrs: { empty: 'true', placeholder: 'example', placeholderColor: 'rgb(152, 162, 179)' }, x: 0, y: 100, w: 400, h: 44,
    style: S({ color: 'rgb(24, 34, 48)', bg: 'rgb(255, 255, 255)', borderWidth: 1, borderColor: 'rgb(234, 236, 240)', radius: 10 }) },
] });
const pairs = W('p.json', { pairs: [
  { figma: 'root', dom: 0, match: 'cao' }, { figma: 'row', dom: 1, match: 'cao', checkText: true },
  { figma: 'btn', dom: 3, match: 'cao' }, { figma: 'inp', dom: 4, match: 'cao', checkText: true },
] });
const out = path.join(dir, 'r.json');
execFileSync('node', [new URL('../compare.mjs', import.meta.url).pathname, '--figma', fig, '--dom', dom, '--pairs', pairs, '--out', out]);
const r = JSON.parse(fs.readFileSync(out, 'utf8'));
const ck = id => r.pairs.find(p => p.figma === id).checks;
assert.strictEqual(ck('root').position.status, 'passed', 'vị trí khung trên trang design không được tính');
assert.strictEqual(ck('row').text_content.status, 'passed', 'chữ trong link con được gộp vào câu');
assert.strictEqual(ck('row').text_color.status, 'mismatch', 'chữ trộn màu: so màu đoạn đầu (#111827) với phần tử bọc câu');
assert.strictEqual(ck('btn').background.status, 'not_comparable', 'màu chuyển sắc không so bằng số');
assert.strictEqual(ck('btn').border.status, 'passed', 'viền trong suốt trên web = không có viền');
assert.strictEqual(ck('inp').text_color.status, 'passed', 'ô trống: so màu chữ gợi ý, không so màu chữ đã nhập');
assert.strictEqual(ck('inp').text_content.status, 'passed', 'ô trống: so chữ gợi ý');
assert.deepStrictEqual(r.findings.map(f => `${f.figma}:${f.prop}`), ['row:màu chữ']);
console.log('compare_fixes: ALL OK');

// figma_meta: node chữ không được có màu nền (lỗi đã gặp: màu chữ bị chép sang `bg`)
{
  const src = W('src.json', { id: 'R', name: 'R', type: 'FRAME', x: 0, y: 0, width: 100, height: 50, fills: [{ type: 'SOLID', color: { r: 1, g: 1, b: 1 } }], children: [
    { id: 'T', name: 'T', type: 'TEXT', x: 0, y: 0, width: 50, height: 20, text: 'あ', fills: [{ type: 'SOLID', color: { r: 0, g: 0, b: 0 } }], fontSize: 14 }] });
  const o = path.join(dir, 'fm.json');
  execFileSync('node', [new URL('../figma_meta.mjs', import.meta.url).pathname, '--in', src, '--out', o, '--source', 'original', '--file-key', 'k', '--file-name', 'f']);
  const t = JSON.parse(fs.readFileSync(o, 'utf8')).nodes.find(n => n.id === 'T');
  assert.strictEqual(t.style.color, '#000000'); assert.strictEqual(t.style.bg, undefined, 'node chữ không có nền');
  console.log('figma_meta text style: OK');
}

// Khung điện thoại (2026-11-30, login 4209:55502): design có thanh trạng thái 44px (đã exclude) và khung Content trong
// suốt bắt đầu ở y=67; web bọc cả trang từ y=0, logo ở y=24 (= 67 - 44 - 1). Logo không được báo lệch 0 → 24.
// report_draft: lệch của khung bọc cả màn trong suốt, rộng của khung chữ, cao chữ lệch ≤ 2px vào phụ lục;
// khung bọc sâu hơn (logo chân trang) lệch vẫn là nghi bug.
{
  const f2 = W('f2.json', { frame: { id: 'root', name: 'Phone', width: 390, height: 844 }, nodes: [
    { id: 'root', name: 'Phone', type: 'frame', parent: 'canvas', x: 900, y: 700, w: 390, h: 844, styleFetched: true, style: { bg: '#ffffff' } },
    { id: 'sb', name: 'Status Bar', type: 'frame', parent: 'root', x: 0, y: 0, w: 390, h: 44, styleFetched: true, style: { bg: '#ffffff' } },
    { id: 'content', name: 'Content', type: 'frame', parent: 'root', x: 0, y: 67, w: 390, h: 743, styleFetched: true, style: { radius: 16 } },
    { id: 'logo', name: 'Logo', type: 'frame', parent: 'content', x: 155, y: 0, w: 80, h: 24, styleFetched: true, style: {} },
    { id: 'title', name: 'Title', type: 'text', parent: 'content', x: 16, y: 56, w: 358, h: 62, text: 'ログイン', styleFetched: true, style: { color: '#000000', fontSize: 14, fontWeight: 400 } },
    { id: 'foot', name: 'Logo 2', type: 'frame', parent: 'content', x: 150, y: 700, w: 89, h: 24, styleFetched: true, style: {} },
    { id: 'ficon', name: 'icon', type: 'frame', parent: 'foot', x: 0, y: 0, w: 24, h: 24, styleFetched: true, style: { bg: '#ff0000' } },
    // logo nhỏ nằm thẳng dưới khung gốc (login 4209:55448): không phải khung bọc cả màn
    { id: 'brand', name: 'Brand', type: 'frame', parent: 'root', x: 150, y: 811, w: 89, h: 24, styleFetched: true, style: {} },
    { id: 'bicon', name: 'bicon', type: 'frame', parent: 'brand', x: 0, y: 0, w: 24, h: 24, styleFetched: true, style: { bg: '#ff0000' } },
  ] });
  const S2 = (o = {}) => S({ gap: [0, 0], margin: [0, 0, 0, 0], ...o });   // dom_extract luôn ghi gap, margin
  const d2 = W('d2.json', { page: { width: 390, height: 844, docHeight: 844 }, nodes: [
    { i: 0, parent: -1, tag: 'body', text: '', x: 0, y: 0, w: 390, h: 844, style: S2({ bg: 'rgb(255, 255, 255)' }) },
    { i: 1, parent: 0, tag: 'main', text: '', x: 0, y: 0, w: 390, h: 844, style: S2() },
    { i: 2, parent: 1, tag: 'img', text: '', x: 155, y: 24, w: 80, h: 24, style: S2() },
    { i: 3, parent: 1, tag: 'h1', text: 'ログイン', x: 75, y: 79, w: 240, h: 60, style: S2() },
    { i: 4, parent: 1, tag: 'div', text: '', x: 120, y: 780, w: 150, h: 24, style: S2() },
    { i: 5, parent: 4, tag: 'img', text: '', x: 120, y: 780, w: 24, h: 24, style: S2({ bg: 'rgb(255, 0, 0)' }) },
    { i: 6, parent: 0, tag: 'div', text: '', x: 120, y: 790, w: 150, h: 24, style: S2() },
    { i: 7, parent: 6, tag: 'img', text: '', x: 120, y: 790, w: 24, h: 24, style: S2({ bg: 'rgb(255, 0, 0)' }) },
  ] });
  const p2 = W('p2.json', { pairs: [
    { figma: 'root', dom: 0, match: 'cao' }, { figma: 'content', dom: 1, match: 'cao' }, { figma: 'logo', dom: 2, match: 'cao' },
    { figma: 'title', dom: 3, match: 'cao', checkText: true }, { figma: 'foot', dom: 4, match: 'cao' }, { figma: 'ficon', dom: 5, match: 'cao' },
    { figma: 'brand', dom: 6, match: 'cao' }, { figma: 'bicon', dom: 7, match: 'cao' },
  ], exclude: [{ figma: 'sb', reason: 'Thanh trạng thái điện thoại' }] });
  const o2 = path.join(dir, 'r2.json');
  execFileSync('node', [new URL('../compare.mjs', import.meta.url).pathname, '--figma', f2, '--dom', d2, '--pairs', p2, '--out', o2]);
  const r2 = JSON.parse(fs.readFileSync(o2, 'utf8'));
  const ck2 = id => r2.pairs.find(p => p.figma === id).checks;
  assert.strictEqual(ck2('logo').position.status, 'passed', 'logo đo từ dưới thanh trạng thái, không theo khung Content lệch');
  assert.strictEqual(ck2('root').position.status, 'passed', 'khung gốc không bị trừ thanh trạng thái');
  const md = path.join(dir, 'draft.md');
  execFileSync('node', [new URL('../report_draft.mjs', import.meta.url).pathname, '--result', o2, '--figma', f2, '--dom', d2, '--figma-link', 'x', '--out', md]);
  const main = fs.readFileSync(md, 'utf8'), appx = fs.readFileSync(md.replace(/\.md$/, '-phuluc.md'), 'utf8');
  const bugTable = main.slice(main.indexOf('## Nghi bug'));
  assert.ok(!/\| Content \|/.test(bugTable) && /\| Content \|/.test(appx), 'khung bọc cả màn trong suốt: vào phụ lục');
  assert.ok(!/rộng 358px/.test(bugTable) && /rộng 358px/.test(appx), 'rộng khung chữ: vào phụ lục');
  assert.ok(!/cao 62px/.test(bugTable), 'cao chữ lệch 2px: vào phụ lục');
  assert.ok(/\| Logo 2 \|/.test(bugTable), 'khung bọc sâu hơn lệch (logo chân trang): vẫn là nghi bug');
  assert.ok(/\| Brand \|/.test(bugTable), 'khối nhỏ trong suốt ngay dưới khung gốc (logo) lệch: vẫn là nghi bug');
  console.log('compare/report_draft khung điện thoại: OK');
  // --clean: xoá chú thích, giữ bảng, báo ô "?" còn sót bằng mã thoát 4
  const cl = spawnSync('node', [new URL('../report_draft.mjs', import.meta.url).pathname, '--clean', md], { encoding: 'utf8' });
  const after = fs.readFileSync(md, 'utf8');
  assert.strictEqual(cl.status, 4, 'còn ô "?" thì thoát mã 4');
  assert.ok(!after.includes('<!--') && after.includes('| Logo 2 |'), 'xoá hết chú thích, giữ nguyên bảng nghi bug');
  fs.writeFileSync(md, after + '\n<!-- chưa đóng\n');
  assert.strictEqual(spawnSync('node', [new URL('../report_draft.mjs', import.meta.url).pathname, '--clean', md]).status, 1, 'chú thích chưa đóng: không ghi');
  console.log('report_draft --clean: OK');
}

// --baseline: lệch đã có ở màn chính (cùng phần tử theo thẻ + chữ, cùng thuộc tính và giá trị) không tính là lệch mới
// của trạng thái, kể cả khi chỉ số phần tử đổi vì trạng thái chèn thêm phần tử.
{
  const fm = W('bm.json', { frame: { id: 'r', name: 'F', width: 300, height: 100 }, nodes: [
    { id: 'r', name: 'F', type: 'frame', parent: 'c', x: 0, y: 0, w: 300, h: 100, styleFetched: true, style: {} },
    { id: 'b', name: 'Button', type: 'frame', parent: 'r', x: 0, y: 0, w: 300, h: 40, styleFetched: true, style: { bg: '#ff0000', radius: 8 } }] });
  const dm = W('bd.json', { page: { width: 300, height: 100, docHeight: 100 }, nodes: [
    { i: 0, parent: -1, tag: 'main', text: '', x: 0, y: 0, w: 300, h: 100, style: S() },
    { i: 1, parent: 0, tag: 'button', text: 'ログイン', x: 0, y: 0, w: 300, h: 40, style: S({ bg: 'rgb(255, 0, 0)', radius: 10 }) }] });
  const pm = W('bp.json', { pairs: [{ figma: 'r', dom: 0, match: 'cao' }, { figma: 'b', dom: 1, match: 'cao' }] });
  const rm = path.join(dir, 'br.json');
  const cmp = new URL('../compare.mjs', import.meta.url).pathname;
  execFileSync('node', [cmp, '--figma', fm, '--dom', dm, '--pairs', pm, '--out', rm]);
  // trạng thái focus: biến thể riêng (id khác), web chèn thêm một phần tử phía trước nên nút là i=2; nền đổi màu
  const fs2 = W('bs.json', { frame: { id: 'v', name: 'Focus=Yes', width: 300, height: 40 }, nodes: [
    { id: 'v', name: 'Focus=Yes', type: 'component', parent: 'set', x: 0, y: 0, w: 300, h: 40, styleFetched: true, style: { bg: '#00ff00', radius: 8 } }] });
  const ds = W('bsd.json', { page: { width: 300, height: 100, docHeight: 100 }, nodes: [
    { i: 0, parent: -1, tag: 'main', text: '', x: 0, y: 0, w: 300, h: 100, style: S() },
    { i: 1, parent: 0, tag: 'p', text: 'x', x: 0, y: 50, w: 10, h: 10, style: S() },
    { i: 2, parent: 0, tag: 'button', text: 'ログイン', x: 0, y: 0, w: 300, h: 40, style: S({ bg: 'rgb(255, 0, 0)', radius: 10 }) }] });
  const ps = W('bsp.json', { pairs: [{ figma: 'v', dom: 2, match: 'cao', skip: ['vị trí'] }] });
  const rs = path.join(dir, 'bsr.json');
  execFileSync('node', [cmp, '--figma', fs2, '--dom', ds, '--pairs', ps, '--baseline', rm, '--baseline-dom', dm, '--out', rs]);
  const r3 = JSON.parse(fs.readFileSync(rs, 'utf8'));
  assert.deepStrictEqual(r3.findings.map(f => f.prop).sort(), ['bo góc', 'màu nền'], 'findings giữ đủ');
  assert.deepStrictEqual(r3.newInState.map(f => f.prop), ['màu nền'], 'bo góc 8 → 10 đã có ở màn chính: không phải lệch mới');
  console.log('compare --baseline: OK');
}
