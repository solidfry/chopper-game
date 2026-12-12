export function setupReview(factory, mode) {
  const s = document.createElement('style');
  s.textContent = `
    .rv-bar{position:absolute;left:4%;top:calc(4% + clamp(72px,5.7vw,100px));display:flex;align-items:center;gap:8px;z-index:10;pointer-events:auto;font-size:13px}
    .rv-bar button{border:1px solid var(--line,#303741);background:#20262f;color:#f1f4f8;font-weight:600;font-size:13px;border-radius:6px;padding:0 13px;min-height:34px;cursor:pointer;transition:background .15s,border-color .15s}
    .rv-bar button:hover{background:#303944;border-color:#56606e}
    .rv-bar button:focus-visible{outline:2px solid var(--accent,#ff7539);outline-offset:2px}
    .rv-bar select{border:1px solid var(--line,#303741);background:#20262f;color:#f1f4f8;font-size:13px;border-radius:6px;min-height:34px;padding:0 8px;cursor:pointer}
    .rv-bar select:focus-visible{outline:2px solid var(--accent,#ff7539);outline-offset:2px}
    .rv-sep{width:1px;height:20px;background:#303741;flex-shrink:0}
    .rv-lbl{font:600 10px Consolas,monospace;letter-spacing:1px;text-transform:uppercase;color:#9aa8b9;margin-right:2px;white-space:nowrap}
    @media(max-width:620px){.rv-bar{left:3%;top:calc(4% + 60px);gap:5px;font-size:11px}.rv-bar button{font-size:11px;padding:0 8px;min-height:30px}.rv-bar select{font-size:11px;min-height:30px;padding:0 4px}}
    @media(max-width:420px){.rv-lbl{display:none}.rv-bar{left:3%;top:calc(4% + 55px);gap:4px}.rv-bar button{padding:0 6px;font-size:10px;min-height:28px}.rv-bar select{font-size:10px;min-height:28px}}
  `;
  document.head.appendChild(s);

  const bar = document.createElement('div');
  bar.className = 'rv-bar';
  bar.setAttribute('role', 'toolbar');
  bar.setAttribute('aria-label', 'Review controls — factory switch replaces parts and paint');

  const lbl1 = document.createElement('span');
  lbl1.className = 'rv-lbl';
  lbl1.textContent = 'Factory';
  bar.appendChild(lbl1);

  const b0 = document.createElement('button');
  b0.type = 'button';
  b0.title = 'Replace all parts & paint with Lance factory preset';
  b0.textContent = 'Lance';
  b0.addEventListener('click', () => { factory(0); });

  const b1 = document.createElement('button');
  b1.type = 'button';
  b1.title = 'Replace all parts & paint with Third Rail factory preset';
  b1.textContent = 'Third Rail';
  b1.addEventListener('click', () => { factory(1); });

  bar.appendChild(b0);
  bar.appendChild(b1);

  const sep = document.createElement('span');
  sep.className = 'rv-sep';
  bar.appendChild(sep);

  const lbl2 = document.createElement('span');
  lbl2.className = 'rv-lbl';
  lbl2.textContent = 'View';
  bar.appendChild(lbl2);

  const sel = document.createElement('select');
  sel.setAttribute('aria-label', 'Review shading mode');

  const opts = [
    ['Livery', 'livery'],
    ['Clay', 'clay'],
    ['Silhouette', 'silhouette']
  ];

  for (const [label, val] of opts) {
    const o = document.createElement('option');
    o.value = val;
    o.textContent = label;
    sel.appendChild(o);
  }

  sel.addEventListener('change', () => mode(sel.value));
  bar.appendChild(sel);

  const stage = document.getElementById('stage');
  if (stage) {
    stage.appendChild(bar);
  } else {
    console.warn('[review] #stage not found — controls not mounted');
  }
}
