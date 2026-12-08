// Run in the page by tests/capture-watch.py: layout, clipping and contrast of the Watch
// view, measured on the live DOM (CV-T07, CV-T10). It reads and returns; it changes nothing.
() => {
  const app = document.querySelector(".app"), stage = document.querySelector(".clay-stage canvas");
  const origin = stage.getBoundingClientRect(), scene = stage.watchScene;
  const box = el => {
    const r = el.getBoundingClientRect();
    return { left: r.left, top: r.top, right: r.right, bottom: r.bottom };
  };
  const shown = el => {
    const r = el.getBoundingClientRect(), s = getComputedStyle(el);
    return r.width > 0 && r.height > 0 && s.visibility !== "hidden" && s.display !== "none" && !el.closest("[hidden]");
  };
  const hit = (a, b) => a.left < b.right - 0.5 && a.right > b.left + 0.5 && a.top < b.bottom - 0.5 && a.bottom > b.top + 0.5;
  const name = el => el.tagName.toLowerCase() + (typeof el.className === "string" && el.className.trim()
    ? "." + el.className.trim().split(/\s+/).join(".") : "");
  const quote = el => name(el) + ' "' + el.textContent.trim().slice(0, 24) + '"';
  const detail = document.querySelector(".watch").dataset.detail !== "none";

  // Pins, panels and badges: no two may overlap, and no pin or badge may cover a head.
  const pieces = [];
  if (!detail) {
    for (const el of document.querySelectorAll(".watch [data-reserve]"))
      if (shown(el)) pieces.push({ kind: "panel", id: name(el), box: box(el) });
    for (const el of document.querySelectorAll('.cue[data-placed="true"]')) pieces.push({ kind: "cue", id: el.dataset.cue, box: box(el) });
    for (const el of document.querySelectorAll(".clay-quantity"))
      if (shown(el)) pieces.push({ kind: "badge", id: el.textContent, box: box(el) });
  }
  const overlaps = [];
  pieces.forEach((a, i) => pieces.slice(i + 1).forEach(b => {
    if (hit(a.box, b.box)) overlaps.push([a.kind + ":" + a.id, b.kind + ":" + b.id]);
  }));
  const reach = 0.3 * scene.pxPerTile, covered = [];
  for (const h of scene.heads.filter(h => h.inside)) {
    const head = { left: origin.left + h.x - reach, right: origin.left + h.x + reach,
      top: origin.top + h.y - reach, bottom: origin.top + h.y + reach };
    for (const p of pieces) if (p.kind !== "panel" && hit(p.box, head)) covered.push([h.id, p.kind + ":" + p.id]);
  }
  const inView = h => h.x >= 0 && h.y >= 0 && h.x < origin.width && h.y < origin.height;
  const expected = detail ? [] : scene.heads.filter(inView).map(h => h.id);
  const placed = detail ? [] : [...document.querySelectorAll('.cue[data-placed="true"]')].map(el => el.dataset.cue);
  const missing = expected.filter(id => !placed.includes(id));
  const outside = pieces.filter(p => p.kind === "cue" && (p.box.left < origin.left - 0.5 || p.box.top < origin.top - 0.5 ||
    p.box.right > origin.right + 0.5 || p.box.bottom > origin.bottom + 0.5)).map(p => p.id);

  // Text: nothing clipped by a box that does not scroll, nothing outside the window.
  const texts = [...app.querySelectorAll("*")].filter(el => shown(el) && !el.closest("svg") && !el.closest("[inert]") &&
    [...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim()));
  const scrolling = s => /auto|scroll/.test(s.overflowY) || /auto|scroll/.test(s.overflowX);
  const clipped = [];
  for (const el of texts) {
    if (el.classList.contains("clay-quantity")) continue; // a badge follows its item past the stage edge
    const s = getComputedStyle(el), r = box(el);
    if ((s.overflowX !== "visible" && el.scrollWidth > el.clientWidth + 1) ||
        (s.overflowY === "hidden" && el.scrollHeight > el.clientHeight + 1)) clipped.push(quote(el) + " clips itself");
    let scrolls = false;
    for (let p = el.parentElement; p && p !== app.parentElement; p = p.parentElement) {
      const ps = getComputedStyle(p);
      if (scrolling(ps)) { scrolls = true; break; }
      if (ps.overflowX === "visible" && ps.overflowY === "visible") continue;
      const pr = box(p);
      if (r.left < pr.left - 1 || r.right > pr.right + 1 || r.top < pr.top - 1 || r.bottom > pr.bottom + 1) {
        clipped.push(quote(el) + " is cut by " + name(p));
        break;
      }
    }
    if (!scrolls && (r.left < -0.5 || r.top < -0.5 || r.right > innerWidth + 0.5 || r.bottom > innerHeight + 0.5))
      clipped.push(quote(el) + " leaves the window");
  }

  // Contrast (WCAG 2): each text colour against the colour painted behind it.
  const parse = c => {
    let m = /^rgba?\(([^)]+)\)$/.exec(c);
    if (m) {
      const v = m[1].split(/[,/ ]+/).map(Number);
      return [v[0], v[1], v[2], v[3] === undefined ? 1 : v[3]];
    }
    m = /^color\(srgb ([^)]+)\)$/.exec(c);
    if (m) {
      const v = m[1].split(/[/ ]+/).map(Number);
      return [v[0] * 255, v[1] * 255, v[2] * 255, v[3] === undefined ? 1 : v[3]];
    }
    throw new Error("colour " + c);
  };
  const over = (top, under) => top.slice(0, 3).map((v, i) => v * top[3] + under[i] * (1 - top[3])).concat(1);
  const lum = c => {
    const [r, g, b] = c.slice(0, 3).map(v => {
      v /= 255;
      return v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4;
    });
    return 0.2126 * r + 0.7152 * g + 0.0722 * b;
  };
  const lowContrast = [];
  let lowest = 99;
  for (const el of texts) {
    let faded = false, ground = null;
    const layers = [];
    for (let p = el; p; p = p.parentElement) {
      const ps = getComputedStyle(p);
      if (Number(ps.opacity) < 1) faded = true;
      const c = parse(ps.backgroundColor);
      if (c[3] > 0) layers.push(c);
      if (c[3] === 1) { ground = c; break; }
      if (p.classList.contains("clay-stage") || p.classList.contains("clay-overlay") || p.classList.contains("cue-layer")) break;
    }
    if (faded) continue; // an inactive control
    if (!ground) {
      lowContrast.push({ el: quote(el), ratio: "no solid ground" });
      continue;
    }
    let back = ground;
    for (const layer of layers.reverse().slice(1)) back = over(layer, back);
    const ink = over(parse(getComputedStyle(el).color), back);
    const a = lum(ink), b = lum(back), ratio = (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05);
    lowest = Math.min(lowest, ratio);
    if (ratio < 4.5) lowContrast.push({ el: quote(el), ratio: Math.round(ratio * 100) / 100 });
  }
  // §6.2: interface text is at least 14 px here (15 px for running text); the letter tile is a mark.
  const small = texts.filter(el => parseFloat(getComputedStyle(el).fontSize) < 14 && el.closest(".watch, .bottombar") &&
    !el.closest(".letter")).map(el => quote(el) + " " + getComputedStyle(el).fontSize);
  return { pins: placed.length, expected: expected.length, missing, overlaps, covered, outside, clipped, lowContrast,
    lowestContrast: Math.round(lowest * 100) / 100, texts: texts.length, small,
    scrolls: document.documentElement.scrollHeight > innerHeight || document.documentElement.scrollWidth > innerWidth };
}
