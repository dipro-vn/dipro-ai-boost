#!/usr/bin/env node
// Gợi ý ghép phần tử design với phần tử web, để AI chỉ phải duyệt thay vì ghép tay từng cặp.
//
// Dùng:
//   node pair_suggest.mjs --figma figma-1440.json --dom dom-1440.json --out pairs-1440.json
//   node pair_suggest.mjs --figma figma-390-<trạng thái>.json --dom dom-390-<trạng thái>.json --root-dom <i> --out ...
//     (--root-dom: trạng thái của một component; gốc Figma là biến thể nằm ở (0,0), ghim nó vào phần tử web <i>
//      để các con được chiếu vào đúng chỗ trên trang; gốc tự có skip vị trí, rộng vì biến thể có bề rộng mẫu)
//     --hidden "<tên lớp>,<tên lớp>": lớp mà instance ở màn chính đã tắt (get_component_states → overrides có "visible");
//      node cùng tên trong biến thể được đưa vào `exclude` kèm lý do, không vào `todo`.
//
// Cách ghép: từ ngoài vào trong theo tầng; mỗi node chọn phần tử web có khung trùng nhiều nhất (IoU) sau khi chiếu
// vào khung của tổ tiên đã ghép, cộng điểm khi chữ giống hệt. Mỗi phần tử web chỉ ghép một lần.
// Ra `{pairs, exclude: [], todo}`: `pairs` có `match` cao / trung bình / thấp; `todo` là node Figma chưa ghép được
// (AI xử lý: ghép tay, `dom: null` nếu thiếu thật, hoặc `exclude` có lý do). Script KHÔNG đặt `skip`, `shiftBy`,
// `exclude`: đó là việc cần hiểu ngữ nghĩa (dữ liệu động, khối thiếu).
// shortcut: chưa ghép được khi web có khối thiếu/thừa làm các khối anh em xô lệch (danh sách dài hơn design),
// hoặc design và web chia lớp khác nhau; khi `todo` lớn hoặc nhiều cặp "thấp" thì ghép tay phần đó như cũ.
import fs from 'fs';
import { parseArgs, need, readJson, kidsMap } from './lib.mjs';

const a = parseArgs(process.argv);
need(a, ['figma', 'dom', 'out']);
const fig = readJson(a.figma), D = readJson(a.dom).nodes;
const F = fig.nodes, byId = new Map(F.map(n => [n.id, n]));
const dKids = kidsMap(D);
const norm = s => (s || '').replace(/\s+/g, '');
const deepText = n => n.text + (dKids.get(n.i) || []).map(deepText).join('');

// Con của group / phép gộp hình / vector có toạ độ không theo cha: không tự ghép (thường là nét vẽ của icon).
const OPAQUE = new Set(['group', 'boolean_operation', 'vector', 'ellipse', 'line', 'star', 'polygon']);
const abs = new Map(), depth = new Map(), skipped = [];
for (const n of F) {
  const p = byId.get(n.parent);
  if (!p) { abs.set(n.id, { x: 0, y: 0, w: n.w, h: n.h }); depth.set(n.id, 0); continue; }
  const pa = abs.get(p.id);
  if (!pa || OPAQUE.has(p.type)) { skipped.push(n.id); continue; }
  abs.set(n.id, { x: pa.x + n.x, y: pa.y + n.y, w: n.w, h: n.h });
  depth.set(n.id, depth.get(p.id) + 1);
}
// Thanh trạng thái điện thoại (giờ, sóng, pin) trong design không phải UI web: loại khỏi phạm vi, kể cả khung bọc
// chỉ chứa nó. Ghi vào `exclude` kèm lý do để compare không coi là thiếu.
const statusIds = new Set(), statusRoots = [];
for (const n of F) {
  if (!/status\s*bar/i.test(n.name) || !abs.has(n.id) || depth.get(n.id) > 3 || abs.get(n.id).y > 10) continue;
  let top = n;
  for (let p = byId.get(top.parent); p && depth.get(p.id) > 0 && F.filter(c => c.parent === p.id).length === 1; p = byId.get(p.parent)) top = p;
  statusRoots.push(top.id);
  (function mark(id) { statusIds.add(id); for (const c of F) if (c.parent === id) mark(c.id); })(top.id);
}
for (const id of statusIds) { abs.delete(id); depth.delete(id); }
// Trạng thái của component: lớp đã tắt ở instance của màn chính (--hidden, theo tên) và con trỏ nhập "|" không so.
// bỏ dấu nháy thừa: shell có thể truyền nguyên `"tên"` (ví dụ `${4:+--hidden "$4"}`), khi đó tên không khớp lớp nào
const hiddenNames = new Set(String(a.hidden || '').split(',').map(x => x.trim().replace(/^["']+|["']+$/g, '')).filter(Boolean));
const autoEx = [], autoIds = new Set();
if (a['root-dom'] != null) for (const n of F) {
  if (autoIds.has(n.parent)) { autoIds.add(n.id); continue; }
  const why = hiddenNames.has(n.name) ? `Lớp "${n.name}" đã tắt ở instance của màn chính (override visible)`
    : n.type === 'text' && norm(n.text) === '|' ? 'Con trỏ nhập nhấp nháy, không đo được' : '';
  if (why) { autoIds.add(n.id); autoEx.push({ figma: n.id, reason: why }); }
}
for (const id of autoIds) { abs.delete(id); depth.delete(id); }
for (const h of hiddenNames) if (!F.some(n => n.name === h))
  console.warn(`pair_suggest: --hidden "${h}" không khớp lớp nào trong biến thể này (biến thể có thể đặt tên khác: exclude tay)`);
const rootDom = a['root-dom'] != null ? D[+a['root-dom']] : null;
if (a['root-dom'] != null && !rootDom) { console.error(`--root-dom ${a['root-dom']}: không có phần tử này trong ${a.dom}`); process.exit(1); }
// Lệch chung của cả màn (ví dụ design có thanh trạng thái điện thoại 44px phía trên, web thì không): lấy trung vị
// độ lệch của các chữ xuất hiện đúng một lần ở cả hai bên rồi dời mọi khung design theo đó trước khi ghép.
{
  const cnt = new Map(), seen = new Map();
  for (const f of F) { const t = norm(f.text); if (t.length >= 2 && abs.has(f.id)) cnt.set(t, (cnt.get(t) || 0) + 1); }
  for (const d of D) { const t = norm(d.text); if (t.length >= 2) seen.set(t, seen.has(t) ? null : d); }
  const dx = [], dy = [];
  for (const f of F) {
    const t = norm(f.text), d = seen.get(t);
    if (cnt.get(t) === 1 && d) { const b = abs.get(f.id); dx.push(d.x - b.x); dy.push(d.y - b.y); }
  }
  const med = v => v.sort((p, q) => p - q)[v.length >> 1];
  const ox = dx.length >= 3 && Math.abs(med(dx)) > 2 ? med(dx) : 0, oy = dy.length >= 3 && Math.abs(med(dy)) > 2 ? med(dy) : 0;
  if ((ox || oy) && !rootDom) {
    for (const [id, b] of abs) if (depth.get(id) > 0) abs.set(id, { ...b, x: b.x + ox, y: b.y + oy });
    console.log(`pair_suggest: design lệch chung so với web ${Math.round(ox)}px ngang, ${Math.round(oy)}px dọc (từ ${dy.length} chữ khớp), đã bù trước khi ghép`);
  }
}
const dDepth = n => { let d = 0; for (let c = n; c.parent >= 0; c = D[c.parent]) d++; return d; };
const iou = (A, B) => {
  const w = Math.min(A.x + A.w, B.x + B.w) - Math.max(A.x, B.x), h = Math.min(A.y + A.h, B.y + B.h) - Math.max(A.y, B.y);
  if (w <= 0 || h <= 0) return 0;
  return w * h / (A.w * A.h + B.w * B.h - w * h);
};

// Ghép từ ngoài vào trong, từng tầng của cây Figma. Node có tổ tiên đã ghép thì vị trí được chiếu vào khung của
// phần tử web của tổ tiên đó, co giãn theo tỉ lệ khung (web thấp hơn design 1px mỗi ô thì ô thứ 10 vẫn đúng chỗ,
// không trượt sang ô bên cạnh như khi so vị trí tuyệt đối). Vẫn xét cả vị trí tuyệt đối (trừ điểm) để không mất
// cặp khi tổ tiên bị ghép nhầm.
// Chữ đầu tiên trong cây con Figma (thường là nhãn của ô, tiêu đề của khối): khi web thiếu một khối, các khối anh em
// bên dưới xô lên và khung không còn trùng; ghép theo nhãn thì vẫn đúng ô.
const fKids = new Map();
for (const n of F) { if (!fKids.has(n.parent)) fKids.set(n.parent, []); fKids.get(n.parent).push(n); }
const firstText = id => { for (const c of fKids.get(id) || []) { const t = norm(c.text) || firstText(c.id); if (t) return t; } return ''; };
const inSub = (d, root) => { for (let c = d; c && c.parent >= 0; c = D[c.parent]) if (c.parent === root.i) return true; return false; };
// Khung bọc chỉ có một con trùng khung (lớp bọc của component): web thường chỉ có một phần tử cho cả hai, nên chỉ ghép
// một node. Con là chữ thì giữ chữ (để so nội dung), con là khung thì giữ khung ngoài.
const skipTwin = new Set();
for (const n of F) {
  const b = abs.get(n.id); if (!b || depth.get(n.id) === 0) continue;
  const kids = (fKids.get(n.id) || []).filter(c => abs.has(c.id));
  if (kids.length !== 1) continue;
  const k = kids[0], kb = abs.get(k.id);
  if (Math.abs(kb.x - b.x) <= 1 && Math.abs(kb.y - b.y) <= 1 && Math.abs(kb.w - b.w) <= 1 && Math.abs(kb.h - b.h) <= 1) skipTwin.add(k.type === 'text' ? n.id : k.id);
}
const usedF = new Set(), usedD = new Set(), pairs = [], domOf = new Map();
const pairedAnc = f => { for (let c = byId.get(f.parent); c; c = byId.get(c.parent)) if (domOf.has(c.id)) return c; return null; };
if (rootDom) {
  const root = F.find(n => depth.get(n.id) === 0);
  usedF.add(root.id); usedD.add(rootDom.i); domOf.set(root.id, rootDom);
  pairs.push({ figma: root.id, dom: rootDom.i, role: rootDom.tag, level: 1, match: 'cao', skip: ['vị trí', 'rộng'],
    note: `${root.name.slice(0, 30)} ↔ <${rootDom.tag}> (ghim bằng --root-dom; biến thể có bề rộng mẫu)` });
}
const byDepth = [...depth.entries()].sort((x, y) => x[1] - y[1]);
for (let k = 0; k < byDepth.length;) {
  const lv = byDepth[k][1], cand = [];
  for (; k < byDepth.length && byDepth[k][1] === lv; k++) {
    const f = byId.get(byDepth[k][0]), fb = abs.get(f.id);
    // bỏ node quá nhỏ cả hai chiều; đường kẻ mảnh (142×1) vẫn ghép
    if ((fb.w < 4 && fb.h < 4) || fb.w < 1 || fb.h < 0.5 || skipTwin.has(f.id)) continue;
    if (OPAQUE.has(f.type) && Math.max(fb.w, fb.h) <= 24) continue;   // nét vẽ bên trong icon: so ở cấp icon
    const A = pairedAnc(f), dA = A && domOf.get(A.id), ab = A && abs.get(A.id);
    const proj = dA && ab.w > 0 && ab.h > 0 ? (() => { const sx = dA.w / ab.w, sy = dA.h / ab.h;
      return { x: dA.x + (fb.x - ab.x) * sx, y: dA.y + (fb.y - ab.y) * sy, w: fb.w * sx, h: fb.h * sy }; })() : null;
    const ft = norm(f.text), label = ft ? '' : firstText(f.id);
    // khung chứa nhiều con: chỉ ghép khi trùng khung rõ; trùng ít thường là phần tử con của nó (để lại cho khung ảo)
    const effKids = id => { const k = (fKids.get(id) || []).filter(c => abs.has(c.id)); return k.length === 1 && skipTwin.has(k[0].id) ? effKids(k[0].id) : k; };
    const minO = effKids(f.id).length >= 2 ? 0.6 : 0.3;
    for (const d of D) {
      if (usedD.has(d.i)) continue;
      const within = !proj || inSub(d, dA);
      if (rootDom && d !== rootDom && !inSub(d, rootDom)) continue;   // trạng thái của một component: chỉ trong phần tử đó
      const o = Math.max(proj && within ? iou(proj, d) : 0, proj ? iou(fb, d) - 0.1 : iou(fb, d));
      const dt = norm(deepText(d));
      // node chữ: chữ giống hệt (kể cả khi phần tử web có thêm con như "必須"). Khung: nhãn đến từ con cháu,
      // không phải chữ của chính phần tử (phần tử đó là của node chữ bên trong)
      const own = norm(d.text);
      // nhãn chỉ dùng cho khung cỡ tương đương (khối lớn chứa nhiều thứ không được ghép vào phần tử con chỉ vì cùng chữ đầu)
      const sizeOk = Math.min(fb.w * fb.h, d.w * d.h) / Math.max(fb.w * fb.h, d.w * d.h, 1) >= 0.5;
      const sameText = ft ? dt === ft || own === ft : label.length >= 2 && sizeOk && dt.startsWith(label) && !own.startsWith(label);
      // khung lệch nhiều nhưng chữ khớp, trong cùng khối cha đã ghép: vẫn là ứng viên (ghép theo chữ)
      if (o < minO && !(sameText && within && (ft || o > 0 || proj))) continue;
      // cùng khung thì chữ chọn phần tử sâu nhất, khung chọn phần tử ngoài cùng (lớp bọc trùng khung)
      const tie = (f.type === 'text' ? 1 : -1) * dDepth(d) * 1e-4;
      // chữ/nhãn khác hẳn (web có chữ nhưng không chứa chữ design): trừ điểm, để ô cùng chỗ nhưng khác nhãn không thắng
      // ô đúng nhãn đã xô lệch. Chỉ là trừ điểm: không có ứng viên nào khác thì vẫn ghép (dữ liệu mock khác dữ liệu thật)
      const key = ft || label, clash = key.length >= 2 && dt && !sameText && !dt.includes(key);
      // node chữ: phần tử có chính chữ đó thắng khối bọc chỉ chứa chữ đó trong con cháu (khối logo + tiêu đề)
      const ownText = ft && own === ft ? 0.2 : 0;
      const icon = !!proj && within && f.type !== 'text' && Math.max(fb.w, fb.h) <= 32 && ['svg', 'img'].includes(d.tag);
      cand.push({ f, d, o, sameText, icon, score: o + (sameText ? 0.5 : 0) + ownText - (clash ? 0.6 : 0) + tie });
    }
  }
  cand.sort((x, y) => y.score - x.score);
  for (const c of cand) {
    if (usedF.has(c.f.id) || usedD.has(c.d.i)) continue;
    usedF.add(c.f.id); usedD.add(c.d.i); domOf.set(c.f.id, c.d);
    pairs.push({
      figma: c.f.id, dom: c.d.i, role: c.f.type === 'text' ? 'text' : c.d.tag, level: Math.min(4, Math.max(1, lv)),
      // icon nhỏ ↔ svg/img trong khối cha đã ghép: khung lệch vài px làm tỉ lệ trùng thấp dù đúng phần tử.
      // Chữ mẫu trong biến thể ("Label Name") rộng khác chữ thật nên trùng khung thấp dù đúng phần tử.
      match: c.o >= 0.8 || (c.sameText && c.o >= 0.5) ? 'cao' : c.o >= 0.5 || c.sameText || (c.icon && c.o > 0) || (rootDom && c.f.type === 'text' && c.o >= 0.3) ? 'trung bình' : 'thấp',
      // biến thể component chứa chữ mẫu ("Title Field"): chỉ đối chiếu chữ khi giống hệt
      ...(c.f.type === 'text' && (!rootDom || c.sameText) ? { checkText: true } : {}),
      ...(c.f.type === 'text' && rootDom && !c.sameText ? { skip: ['rộng', 'vị trí'] } : {}),   // rộng theo chữ mẫu
      note: `${c.f.name.slice(0, 30)} ↔ <${c.d.tag}>${c.sameText ? (c.f.text ? ', chữ giống' : ', cùng nhãn') : ''}, trùng khung ${Math.round(c.o * 100)}%${c.o < 0.3 ? ' (ghép theo chữ, khung lệch: kiểm khối thiếu/thừa phía trên)' : ''}`,
    });
  }
}
// Chữ bên trong ô nhập (chữ gợi ý, chữ đã nhập) hoặc phần tử web có chữ riêng: web chỉ có một phần tử cho cả khung và chữ,
// nên node chữ Figma chưa ghép mà cha đã ghép vào phần tử đó thì ghép chung (chỉ so style chữ, không so khung).
for (const f of F) {
  if (usedF.has(f.id) || f.type !== 'text' || !abs.has(f.id)) continue;
  const d = domOf.get(pairedAnc(f)?.id);   // cha gần nhất đã ghép (design có thể bọc chữ thêm một khung)
  if (!d || !(['input', 'textarea'].includes(d.tag) || norm(d.text))) continue;   // `text` của web là chữ riêng của phần tử
  usedF.add(f.id);
  pairs.push({ figma: f.id, dom: d.i, role: 'text', level: 4, match: 'trung bình', skip: ['vị trí', 'rộng', 'cao'],
    note: `${f.name.slice(0, 30)} ↔ chữ trong <${d.tag}> đã ghép với khung cha (chỉ so style chữ)` });
}
// Khung design không có phần tử web riêng (web không bọc các con bằng một thẻ): gợi ý khung ảo = vùng bao các con
// đã ghép, tính theo phần tử web chung gần nhất của chúng.
const domAnc = d => { const out = []; for (let c = d; c; c = c.parent >= 0 ? D[c.parent] : null) out.push(c); return out; };
for (const f of F) {
  if (usedF.has(f.id) || skipTwin.has(f.id) || !abs.has(f.id) || depth.get(f.id) === 0 || !['frame', 'instance', 'component'].includes(f.type)) continue;
  const desc = [];
  (function walk(id) { for (const c of fKids.get(id) || []) { if (domOf.has(c.id)) desc.push(domOf.get(c.id)); else walk(c.id); } })(f.id);
  if (desc.length < 2) continue;
  const u = { x: Math.min(...desc.map(d => d.x)), y: Math.min(...desc.map(d => d.y)) };
  u.w = Math.max(...desc.map(d => d.x + d.w)) - u.x; u.h = Math.max(...desc.map(d => d.y + d.h)) - u.y;
  const common = domAnc(desc[0]).find(A => desc.every(d => domAnc(d).includes(A)));
  if (!common) continue;
  const r = v => Math.round(v * 100) / 100;
  usedF.add(f.id);
  pairs.push({ figma: f.id, dom: null, domBox: { of: common.i, inset: [r(u.y - common.y), r(common.x + common.w - u.x - u.w), r(common.y + common.h - u.y - u.h), r(u.x - common.x)] },
    role: 'block', level: Math.min(4, Math.max(1, depth.get(f.id))), match: 'trung bình',
    note: `${f.name.slice(0, 30)}: khung ảo bao ${desc.length} phần tử con đã ghép (web không có phần tử riêng)` });
}
const order = new Map(F.map((n, i) => [n.id, i]));
pairs.sort((x, y) => order.get(x.figma) - order.get(y.figma));
// Trạng thái của component: phần tử đứng sau một chữ mẫu ("Title Field" ↔ nhãn thật) bị chữ đó đẩy ngang, cạnh phải thì
// theo bề rộng mẫu: không so vị trí ngang (vị trí dọc, kích thước, style vẫn so).
if (rootDom) for (const p of pairs) {
  const f = byId.get(p.figma);
  const pushed = (fKids.get(f.parent) || []).some(sb => sb.type === 'text' && sb.x < f.x && pairs.some(q => q.figma === sb.id && q.dom != null && !q.checkText));
  if (pushed) p.skip = [...new Set([...(p.skip || []), 'vị trí trái', 'vị trí phải'])];
}
const todo = F.filter(n => !usedF.has(n.id) && !statusIds.has(n.id) && !skipTwin.has(n.id) && !autoIds.has(n.id)).map(n => {
  const b = abs.get(n.id);
  // node Figma trùng khung với node đã ghép (khung bọc chỉ có một con): web thường chỉ có một phần tử cho cả hai
  const twin = b && pairs.find(p => iou(b, abs.get(p.figma)) >= 0.95);
  return {
    figma: n.id, name: n.name, type: n.type,
    why: !b ? 'nằm trong hình vẽ (group/vector)'
      : twin ? `trùng khung với ${twin.figma} (đã ghép phần tử web ${twin.dom}): khung ảo domBox {"of": ${twin.dom}, "inset": [0,0,0,0]} hoặc để chưa ghép`
      : OPAQUE.has(n.type) ? 'nét vẽ nhỏ (so ở cấp icon/khối cha)' : 'không có phần tử web trùng khung',
  };
});
const exclude = [...(statusRoots.length ? [{ figma: statusRoots, reason: 'Thanh trạng thái điện thoại (giờ, sóng, pin) trong design, không phải UI web' }] : []), ...autoEx];
fs.writeFileSync(a.out, JSON.stringify({ pairs, exclude, todo, twins: [...skipTwin] }, null, 1));
const cnt = k => pairs.filter(p => p.match === k).length;
console.log(`pair_suggest: ${F.length} node Figma | ghép ${pairs.length} (cao ${cnt('cao')}, trung bình ${cnt('trung bình')}, thấp ${cnt('thấp')}) | chưa ghép ${todo.length} | khung bọc trùng bỏ qua ${skipTwin.size}${statusRoots.length ? ' | đã loại thanh trạng thái' : ''}\n  -> ${a.out}`);
