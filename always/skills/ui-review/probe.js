// Deterministic UI probe. Run in the page: agent-browser --session <s> eval "$(cat probe.js)" > out.json
// Output is a JSON string (may be double-encoded). Every hit is a lead until confirmed in a screenshot or the DOM.
// Colours resolve through a canvas, so lab()/oklch() (Tailwind v4) compare correctly.
// simplified: background walk stops at the first opaque colour and assumes white when none is found. upgrade when: a dark-theme app reports contrast hits that the screenshot contradicts.
(() => {
  const out = {}
  const add = (key, el, details) => {
    const group = out[key] ??= { count: 0, hits: [] }
    group.count++
    if (group.hits.length < 12) {
      group.hits.push({ sel: sel(el), text: (el.innerText || el.getAttribute('aria-label') || '').trim().slice(0, 60), ...details })
    }
  }
  const sel = el => { const p = []; for (let n = el; n && n.nodeType === 1 && p.length < 4; n = n.parentElement) { let s = n.tagName.toLowerCase(); if (n.id) { p.unshift(s + '#' + n.id); break } const t = n.getAttribute('data-testid'); if (t) { p.unshift(`${s}[data-testid="${t}"]`); break } p.unshift(s + (n.classList[0] ? '.' + n.classList[0] : '')) } return p.join('>') }
  const cx = Object.assign(document.createElement('canvas'), { width: 1, height: 1 }).getContext('2d', { willReadFrequently: true })
  const rgb = c => { cx.clearRect(0, 0, 1, 1); cx.fillStyle = '#000'; cx.fillStyle = c; cx.fillRect(0, 0, 1, 1); const [r, g, b, a] = cx.getImageData(0, 0, 1, 1).data; return [r, g, b, a / 255] }
  const lum = ([r, g, b]) => { const f = v => (v /= 255) <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b) }
  const ratio = (a, b) => { const [x, y] = [lum(a), lum(b)].sort((p, q) => q - p); return (x + 0.05) / (y + 0.05) }
  const bgOf = el => { for (let n = el; n; n = n.parentElement) { const s = getComputedStyle(n); if (s.backgroundImage !== 'none') return null; const c = rgb(s.backgroundColor); if (c && (c[3] ?? 1) > 0.9) return c } return [255, 255, 255] }
  const chroma = ([r, g, b]) => Math.max(r, g, b) - Math.min(r, g, b)
  const visible = el => { const r = el.getBoundingClientRect(), s = getComputedStyle(el); return r.width > 1 && r.height > 1 && s.visibility !== 'hidden' && +s.opacity > 0.05 }
  for (const el of document.querySelectorAll('body *')) {
    if (!visible(el)) continue
    const s = getComputedStyle(el), own = [...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())
    if (own) {
      const fg = rgb(s.color), bg = bgOf(el), px = parseFloat(s.fontSize), large = px >= 24 || (px >= 18.66 && +s.fontWeight >= 700)
      if (fg && bg) { const r = ratio(fg, bg); if (r < (large ? 3 : 4.5)) add('low-contrast', el, { ratio: +r.toFixed(2), fg: s.color, bg: `rgb(${bg.slice(0, 3)})` }) ; if (chroma(fg) < 16 && lum(fg) > 0.05 && lum(fg) < 0.7 && chroma(bg) > 40 && lum(bg) < 0.9) add('gray-on-color', el, { fg: s.color }) }
      if (px < 12) add('tiny-text', el, { px })
      if (s.backgroundClip === 'text' || s.webkitBackgroundClip === 'text') add('gradient-text', el, {})
      if (/[\u{1F300}-\u{1FAFF}☀-➿]/u.test(el.textContent) && el.textContent.trim().length <= 3) add('emoji-icon', el, {})
    }
    const radius = parseFloat(s.borderTopLeftRadius), bw = ['Left', 'Right', 'Top', 'Bottom'].map(k => parseFloat(s['border' + k + 'Width']))
    if (radius >= 4 && Math.max(...bw) >= 2 && bw.filter(w => w === Math.max(...bw)).length === 1) add('side-stripe', el, { borders: bw })
    const card = n => { const c = getComputedStyle(n); return parseFloat(c.borderTopLeftRadius) >= 6 && (c.boxShadow !== 'none' || parseFloat(c.borderTopWidth) > 0) && n.getBoundingClientRect().width > 120 }
    if (card(el) && el.parentElement?.closest('*') && [...function* () { for (let n = el.parentElement; n && n !== document.body; n = n.parentElement) yield n }()].some(card)) add('nested-card', el, {})
    if (el.matches('button,a[href],[role=button],input,select,[role=tab],[role=checkbox],[role=switch]')) {
      const r = el.getBoundingClientRect(); if ((r.width < 24 || r.height < 24) && !el.closest('p,li,td')) add('small-target', el, { w: Math.round(r.width), h: Math.round(r.height) })
      if (!el.matches('input,select') && !(el.innerText.trim() || el.getAttribute('aria-label') || el.getAttribute('title') || el.querySelector('[aria-label],title,img[alt]'))) add('unnamed-control', el, {})
      if (el.matches('input:not([type=hidden]),select') && !(el.labels?.length || el.getAttribute('aria-label') || el.getAttribute('aria-labelledby'))) add('unlabeled-input', el, { type: el.type })
    }
    if (el.scrollWidth > el.clientWidth + 2 && ['visible', 'hidden', 'clip'].includes(s.overflowX) && s.textOverflow !== 'ellipsis' && own) add('clipped-text', el, {})
  }
  // A control whose centre hit-tests to something else is covered (floating button, sticky header, toast). Run at the scroll positions you care about, including full scroll.
  for (const el of document.querySelectorAll('a[href],button,input,select,textarea,[role=button],[tabindex]:not([tabindex="-1"])')) {
    if (!visible(el)) continue
    const r = el.getBoundingClientRect(), x = r.left + r.width / 2, y = r.top + r.height / 2
    if (x < 0 || y < 0 || x >= innerWidth || y >= innerHeight) continue
    const top = document.elementFromPoint(x, y)
    if (top && top !== el && !el.contains(top) && !top.contains(el)) add('covered-control', el, { by: sel(top) })
  }
  let last = 0; for (const h of document.querySelectorAll('h1,h2,h3,h4,h5,h6')) { if (!visible(h)) continue; const l = +h.tagName[1]; if (last && l > last + 1) add('heading-skip', h, { from: last, to: l }); last = l }
  if (document.documentElement.scrollWidth > innerWidth + 1) out['page-hscroll'] = { count: 1, hits: [{ scrollWidth: document.documentElement.scrollWidth, viewport: innerWidth }] }
  const fonts = new Set([...document.querySelectorAll('body *')].filter(visible).map(e => getComputedStyle(e).fontFamily.split(',')[0])); out.fontFamilies = [...fonts]
  const sizes = {}; for (const e of document.querySelectorAll('body *')) if (visible(e) && e.childNodes[0]?.nodeType === 3) sizes[getComputedStyle(e).fontSize] = (sizes[getComputedStyle(e).fontSize] || 0) + 1; out.fontSizes = sizes
  return JSON.stringify(out)
})()
