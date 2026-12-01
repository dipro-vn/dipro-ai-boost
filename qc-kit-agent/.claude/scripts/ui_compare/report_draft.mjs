#!/usr/bin/env node
// Soạn sẵn báo cáo ui-compare dạng một trang + file phụ lục, để AI chỉ phải duyệt và viết lời.
//
// Dùng:
//   node report_draft.mjs --result D/result-390.json --figma D/figma-390.json --dom D/dom-390.json
//        --pixel D/pixel-390/pixel.json --coverage D/coverage-390.md --figma-link <link>
//        --out testing/<m>/<m>-uicompare-vN.md [--steps D/steps-390.json]
//   node report_draft.mjs --clean testing/<m>/<m>-uicompare-vN.md
//        (sau khi AI điền xong: xoá mọi chú thích `<!-- -->`, báo ô `?` còn sót; thay cho sed, từng xoá nhầm cả báo cáo)
//
// Ra hai file:
//   <out>            báo cáo chính (QC đọc, gửi dev): bảng đầu, kết luận, BẢNG NGHI BUG (một dòng một mục, đã gom các
//                    lệch giống nhau ở nhiều phần tử), trạng thái, chưa kiểm. Chỗ AI phải viết đánh dấu `<!-- AI: -->`
//                    hoặc ô `?`.
//   <out>-phuluc.md  phụ lục (script viết hết, AI không sửa): khác biệt có thể không nhìn thấy (để AI xác nhận rồi
//                    xoá khỏi bảng chính), toàn bộ lệch theo phần tử, phần tử chưa ghép, phạm vi kiểm tra, đã khớp.
// Số liệu, ảnh, gợi ý CSS lấy từ file kết quả; không đoán. Thiếu file đầu vào bắt buộc thì báo lỗi, không ghi.
import fs from 'fs';
import path from 'path';
import { parseArgs, need, readJson, parseColor } from './lib.mjs';

const a = parseArgs(process.argv);
if (a.clean) {
  const md = fs.readFileSync(a.clean, 'utf8');
  const out = md.replace(/<!--[\s\S]*?-->/g, '').replace(/[ \t]+$/gm, '').replace(/\n{3,}/g, '\n\n');
  // chú thích chưa đóng (`<!--` không có `-->`) sẽ nuốt cả phần sau: không ghi
  if (out.includes('<!--') || !out.includes('## Nghi bug')) { console.error('report_draft --clean: còn chú thích chưa đóng hoặc mất mục "Nghi bug", không ghi'); process.exit(1); }
  fs.writeFileSync(a.clean, out);
  const left = out.split('\n').filter(l => /\|\s*\?\s*\|/.test(l));
  console.log(`report_draft --clean: đã xoá ${(md.match(/<!--/g) || []).length} chú thích -> ${a.clean}` + (left.length ? `\n  CÒN ${left.length} ô "?" chưa điền:\n  ${left.join('\n  ')}` : ''));
  process.exit(left.length ? 4 : 0);
}
need(a, ['result', 'figma', 'dom', 'out']);
const R = readJson(a.result), F = readJson(a.figma), Dm = readJson(a.dom);
const PX = a.pixel && fs.existsSync(a.pixel) ? readJson(a.pixel) : null;
const fig = new Map(F.nodes.map(n => [n.id, n])), dom = new Map(Dm.nodes.map(n => [n.i, n]));
const outDir = path.dirname(a.out);
const appendix = a.out.replace(/\.md$/i, '') + '-phuluc.md';
const rel = p => path.relative(outDir, p).split(path.sep).join('/');
const pxBy = new Map((PX?.results || []).map(r => [r.figma, r]));
const pxDir = a.pixel ? path.dirname(a.pixel) : null;
const today = new Date().toLocaleDateString('sv-SE');

const fname = id => (fig.get(id)?.text || fig.get(id)?.name || String(id)).replace(/\s+/g, ' ').slice(0, 24);
const cell = s => String(s ?? '').replace(/\|/g, '\\|').replace(/\n/g, ' ');
const unit = p => /^(rộng|cao|đệm|bo góc|độ dày viền|cỡ chữ|chiều cao dòng|khoảng cách)/.test(p) ? 'px' : '';
const val = (p, v) => (typeof v === 'number' ? `${v}${unit(p)}` : String(v ?? ''));
const img = id => {
  const r = pxBy.get(id);
  if (!r || r.status !== 'compared' || !pxDir || r.aligned?.regions === 0) return '';
  return `![](${rel(path.join(pxDir, r.diffFile))})`;
};

// ---- gợi ý chỗ sửa: thẻ + thuộc tính CSS + giá trị của phần tử web (AI xác minh)
const CSS = [
  [/^đệm/, s => `padding: ${s.padding.join('px ')}px`], [/^bo góc/, s => `border-radius: ${s.radius}px`],
  [/^cỡ chữ/, s => `font-size: ${s.fontSize}px`], [/^chiều cao dòng/, s => `line-height: ${s.lineHeight}px`],
  [/^độ đậm/, s => `font-weight: ${s.fontWeight}`], [/^màu chữ gợi ý/, () => 'màu `placeholder`'],
  [/^màu chữ/, s => `color: ${s.color}`], [/^màu nền/, s => `background: ${s.bg}`],
  [/^độ dày viền|^màu viền/, s => `border: ${s.borderWidth}px ${s.borderColor}`], [/^độ mờ/, s => `opacity: ${s.opacity}`],
  [/^font$/, s => `font-family: ${s.fontFamily}`],
];
const fix = f => {
  const n = f.dom != null ? dom.get(f.dom) : null;
  if (!n) return '';
  if (f.group === 'text') return n.attrs?.empty && n.attrs.placeholder ? `\`placeholder\` của \`${n.tag}\`` : `chữ trong \`${n.tag}\``;
  if (f.group === 'position') { const p = n.parent >= 0 ? dom.get(n.parent) : null; return p ? `\`${p.tag}\` có \`gap: ${p.style.gap[0]}px\`, \`${n.tag}\` có \`margin: ${n.style.margin.join('px ')}px\` (giả thuyết)` : ''; }
  if (f.group === 'size') return `\`${n.tag}\` (${f.prop} ${val(f.prop, f.actual)})`;
  const c = CSS.find(([re]) => re.test(f.prop));
  return c ? `\`${n.tag}\` có \`${c[1](n.style)}\`` : `\`${n.tag}\``;
};

// ---- khác biệt có thể không nhìn thấy (đủ điều kiện "cách dựng lớp" trong skill; AI xem ảnh rồi xác nhận)
const sizeBad = new Set(R.findings.filter(f => f.group === 'size').map(f => `${f.figma}|${f.prop}`));
const alpha = c => parseColor(c)?.[3] ?? 1;
const transparent = n => { const s = n.style || {}; return n.styleFetched === true && (!s.bg || alpha(s.bg) < 0.02) && !s.borderWidth && !s.bgGradient && !s.shadow; };
const pairedIds = new Set((R.pairs || []).map(p => p.figma).filter(Boolean));
const pairedBelow = id => [...pairedIds].some(pid => { for (let c = fig.get(pid); c; c = fig.get(c.parent)) if (c.parent === id) return true; return false; });
const fontOrTextBad = new Set(R.findings.filter(f => f.prop === 'cỡ chữ' || f.group === 'text').map(f => f.figma));
const kbWhy = f => {
  const s = fig.get(f.figma)?.style || {};
  if (f.prop === 'màu nền' && alpha(f.expected) < 0.02 && /^#f{6}/i.test(String(f.actual))) return 'nền trắng trên trang trắng';
  if (/^đệm (trên|dưới)/.test(f.prop) && !sizeBad.has(`${f.figma}|cao`)) return 'chiều cao khớp, nội dung cùng chỗ';
  if (/^đệm (trái|phải)/.test(f.prop) && !sizeBad.has(`${f.figma}|rộng`)) return 'chiều rộng khớp, nội dung cùng chỗ';
  if (f.prop === 'bo góc' && (!s.bg || alpha(s.bg) < 0.02) && !s.borderWidth && !s.bgGradient) return 'khung không có nền, không viền';
  const n = fig.get(f.figma);
  // chỉ khung bọc cấp đầu (design vẽ khung điện thoại, web bọc cả trang): compare đo con của nó theo khung gốc.
  // Khung bọc sâu hơn (ví dụ logo) lệch thì con dịch theo, nhìn thấy được: giữ trong bảng nghi bug.
  if (n && n.type !== 'text' && n.parent === F.frame.id && n.w >= 0.9 * F.frame.width && n.h >= 0.5 * F.frame.height &&
      (f.group === 'size' || f.group === 'position') && transparent(n) && pairedBelow(n.id))
    return 'khung bọc cả màn trong suốt (không nền, không viền), phần tử bên trong đã so riêng';
  if (n?.type === 'text' && !fontOrTextBad.has(f.figma)) {
    if (f.prop === 'rộng') return 'khung chữ rộng hẹp khác nhau, chữ và cỡ chữ khớp (xem chữ có lệch chỗ không)';
    if (f.prop === 'cao' && Math.abs(f.delta) <= 2) return 'khung chữ cao lệch ≤ 2px (chiều cao dòng)';
  }
  return '';
};

// ---- gom: cùng thuộc tính + cùng giá trị design/web ở nhiều phần tử => một dòng
const ORDER = { missing: 0, extra: 1, size: 2, position: 2, style: 3, text: 4 };
const groups = new Map(), kb = new Map();
for (const f of R.findings) {
  if (f.group === 'invalid') continue;
  const why = kbWhy(f);
  const key = `${f.group}|${f.prop}|${f.expected}|${f.actual}` + (f.group === 'size' || f.group === 'position' || f.group === 'missing' || f.group === 'extra' ? `|${f.figma}|${f.dom}` : '');
  const target = why ? kb : groups;
  if (!target.has(key)) target.set(key, { ...f, why, items: [] });
  target.get(key).items.push(f);
}
const rows = [...groups.values()].sort((x, y) => (ORDER[x.group] - ORDER[y.group]) || ((x.level ?? 9) - (y.level ?? 9)));
const where = g => { const names = [...new Set(g.items.map(f => f.figma ? fname(f.figma) : `\`${dom.get(f.dom)?.tag}\``))]; return names.slice(0, 3).join(', ') + (names.length > 3 ? ` +${names.length - 3}` : ''); };
const cnt = { TH: 0, TR: 0, SA: 0 };
const code = g => { const c = g.group === 'missing' ? 'TH' : g.group === 'extra' ? 'TR' : 'SA'; return `${c}-${String(++cnt[c]).padStart(2, '0')}`; };
const row = g => {
  const design = g.group === 'missing' ? 'có' : g.group === 'extra' ? 'không có' : `${g.prop} ${val(g.prop, g.expected)}`;
  const actual = g.group === 'missing' ? 'không có' : g.group === 'extra' ? 'có' : `${g.prop} ${val(g.prop, g.actual)}`;
  const im = g.items.map(f => img(f.figma)).find(Boolean) || '';
  return `| ${code(g)} | ${cell(where(g))} | ${cell(design)} | ${cell(actual)} | ${cell(fix(g.items[0]))} | ? | ${im} |`;
};

// ---- báo cáo chính
const fr = R.meta.figmaFrame, pg = Dm.page, src = Object.values(F.sources || {})[0];
const L = [];
L.push(`# So sánh UI với design: ${fr.name}`, '',
  `<!-- BẢN NHÁP do report_draft.mjs tạo ${today}. AI: gộp/xoá dòng báo nhầm (xem ảnh), điền cột "Người xử lý" (dev/designer/BA/QC), viết lại ô cho QC đọc (tối đa ~20 chữ), thêm dòng lỗi script không bắt được và dòng trạng thái, đánh số lại, rồi xoá mọi dòng chú thích. Dòng nào thật ra không nhìn thấy thì xoá khỏi bảng (phụ lục đã ghi). -->`, '',
  '| Mục | Nội dung |', '|---|---|',
  `| Màn hình | ${fr.name} <!-- AI: trạng thái màn --> |`,
  `| Link Figma | ${a['figma-link'] || '<!-- AI: link -->'} |`,
  `| URL | ${pg.url} |`,
  `| Kích thước | ${pg.width}px (cửa sổ ${pg.width}×${pg.height}, khung design ${fr.width}×${fr.height})${pg.overflowX ? '; **trang bị tràn ngang**' : ''} |`,
  `| Ngày | ${today} |`);
if (a.steps && fs.existsSync(a.steps)) {
  const st = fs.readFileSync(a.steps, 'utf8').trim();
  L.push(`| Thao tác trước khi đo | ${st === '[]' ? 'Không thao tác: mở trang và đo ngay' : '`' + cell(st) + '` <!-- AI: diễn giải -->'} |`);
}
L.push(`| Mức lệch được bỏ qua | Lệch tới ${R.meta.tolerance}px về vị trí, kích thước; màu gần như giống hệt |`,
  `| Nguồn design | ${src ? `File "${src.fileName}", lấy ngày ${src.retrievedAt}` : '?'} |`,
  `| Design so với mốc | <!-- AI: kết quả diff_design --> |`,
  `| Chi tiết | [Phụ lục: số đo từng phần tử, khác biệt không nhìn thấy, phạm vi kiểm tra](${path.basename(appendix)}) |`, '');
L.push('## Kết luận', '', '<!-- AI: 1 đến 2 câu: số nghi bug và mục đáng sửa nhất -->', '');
L.push('## Nghi bug', '', '| Mã | Ở đâu | Design | Thực tế | Sửa ở đâu | Người xử lý | Ảnh |', '|---|---|---|---|---|---|---|',
  ...(rows.length ? rows.map(row) : ['| — | Script không ghi nhận lệch | | | | | |']), '',
  '<!-- AI: câu hỏi cho người xử lý viết dưới bảng, mỗi câu một dòng: "SA-02, hỏi designer: ..." -->', '');
L.push('## Trạng thái khi thao tác', '', '<!-- AI: bảng | Phần tử | Trạng thái | Design | Web (cách tạo) | Kết quả |; nghi bug của trạng thái thêm vào bảng Nghi bug, cột "Ở đâu" ghi cả thao tác. -->', '');
L.push('## Chưa kiểm', '');
const um = R.elements.unmatchedFigma || [];
if (R.uncertain.length) L.push(`- Ghép chưa chắc (không báo bug): ${[...new Set(R.uncertain.map(f => fname(f.figma)))].join(', ')}.`);
if (R.unmatchedDomCandidates.total) L.push(`- ${R.unmatchedDomCandidates.total} khối web chưa ghép (ứng viên thừa, xem phụ lục). <!-- AI: xác minh -->`);
L.push(`- ${um.length} phần tử design chưa ghép (danh sách ở phụ lục). <!-- AI: một câu kết luận: có cái nào thiếu thật không -->`,
  '- <!-- AI: trạng thái chưa so, kích thước chưa có khung design; tối đa 5 dòng cho cả mục -->', '');
fs.writeFileSync(a.out, L.join('\n'));

// ---- phụ lục
const P = [`# Phụ lục: ${fr.name} (${pg.width}px)`, '', `Script tạo ngày ${today}. Báo cáo chính: [${path.basename(a.out)}](${path.basename(a.out)}).`, ''];
P.push('## Khác biệt có thể không nhìn thấy', '', 'Không tính là nghi bug nếu ảnh hai bên giống nhau. Lý do do script đoán theo quy tắc trong skill; AI xem ảnh để xác nhận, mục nào thấy khác thì đưa lại vào bảng nghi bug của báo cáo chính.', '',
  '| Ở đâu | Design | Thực tế | Vì sao có thể không nhìn thấy |', '|---|---|---|---|',
  ...([...kb.values()].map(g => `| ${cell(where(g))} | ${cell(`${g.prop} ${val(g.prop, g.expected)}`)} | ${cell(`${g.prop} ${val(g.prop, g.actual)}`)} | ${g.why} |`)), '');
P.push('## Toàn bộ lệch script ghi nhận', '', '| Phần tử design | Phần tử web | Thuộc tính | Design | Thực tế | Ghi chú |', '|---|---|---|---|---|---|',
  ...R.findings.map(f => `| ${cell(f.figma ? fname(f.figma) : '')} | ${f.dom != null ? '`' + (dom.get(f.dom)?.tag || '') + '`' : ''} | ${cell(f.prop)} | ${cell(val(f.prop, f.expected))} | ${cell(val(f.prop, f.actual))} | ${cell(f.detail)} |`),
  ...R.inherited.map(f => `| ${cell(fname(f.figma))} | | ${cell(f.prop)} | ${cell(val(f.prop, f.expected))} | ${cell(val(f.prop, f.actual))} | lệch theo khối cha: ${cell(f.detail)} |`), '');
if (um.length) {
  const g = new Map();
  for (const n of um) { const k = `${n.name} (${n.type})`; g.set(k, (g.get(k) || 0) + 1); }
  P.push('## Phần tử design chưa ghép', '', [...g].map(([k, c]) => c > 1 ? `${k} ×${c}` : k).join(', ') + '.', '');
}
if (a.coverage && fs.existsSync(a.coverage)) P.push(fs.readFileSync(a.coverage, 'utf8').trim(), '');
const okNames = (R.okComplete || []).map(fname);
if (okNames.length) P.push('## Đã so và khớp mọi phép', '', okNames.join(', ') + '.', '');
fs.writeFileSync(appendix, P.join('\n'));

console.log(`report_draft: ${rows.length} dòng nghi bug nháp (từ ${R.findings.length} lệch), ${kb.size} khác biệt có thể không nhìn thấy (phụ lục)\n  -> ${a.out}\n  -> ${appendix}`);
