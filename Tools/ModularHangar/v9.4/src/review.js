export function setupReview(presets, factory, mode) {
  const s = document.createElement('style');
  s.textContent = `
    .rv-bar{position:absolute;left:4%;top:calc(4% + clamp(72px,5.7vw,100px));display:flex;align-items:center;gap:8px;z-index:10;pointer-events:auto;font-size:13px}
    .rv-bar select{border:1px solid var(--line,#303741);background:#20262f;color:#f1f4f8;font-size:13px;border-radius:6px;min-height:34px;padding:0 8px;cursor:pointer}
    .rv-bar select:focus-visible{outline:2px solid var(--accent,#ff7539);outline-offset:2px}
    .rv-sep{width:1px;height:20px;background:#303741;flex-shrink:0}
    .rv-lbl{font:600 10px Consolas,monospace;letter-spacing:1px;text-transform:uppercase;color:#9aa8b9;margin-right:2px;white-space:nowrap}
    @media(max-width:620px){.rv-bar{left:3%;top:calc(4% + 60px);gap:5px;font-size:11px}.rv-bar select{font-size:11px;min-height:30px;padding:0 4px}}
    @media(max-width:420px){.rv-lbl{display:none}.rv-bar{left:3%;top:calc(4% + 55px);gap:4px}.rv-bar select{font-size:10px;min-height:28px}}
  `;
  document.head.appendChild(s);

  const bar = document.createElement('div');
  bar.className = 'rv-bar';
  bar.setAttribute('role', 'toolbar');
  bar.setAttribute('aria-label', 'Review controls — factory switch replaces parts and paint');

  const opt = (label, val) => {
    const o = document.createElement('option');
    o.value = val;
    o.textContent = label;
    return o;
  };

  // Build preset select
  const buildSel = document.createElement('select');
  buildSel.setAttribute('aria-label', 'Build preset');
  buildSel.title = 'Presets replace paint and parts';

  const placeholder = opt('Load preset', '');
  placeholder.disabled = true;

  function setPresets(presets) {
    buildSel.replaceChildren(placeholder);
    placeholder.selected=true;
    const groups = new Map();
    presets.forEach(({name,group},i) => {
      if(!groups.has(group)){
        const el = document.createElement('optgroup');
        el.label = group;
        groups.set(group,el);
        buildSel.appendChild(el);
      }
      groups.get(group).appendChild(opt(name, i));
    });
  }
  setPresets(presets);

  buildSel.addEventListener('change', () => {
    factory(Number(buildSel.value));
    buildSel.value = '';
  });
  bar.appendChild(buildSel);

  const sep = document.createElement('span');
  sep.className = 'rv-sep';
  bar.appendChild(sep);

  // Shading mode select
  const lbl2 = document.createElement('span');
  lbl2.className = 'rv-lbl';
  lbl2.textContent = 'View';
  bar.appendChild(lbl2);

  const modeSel = document.createElement('select');
  modeSel.setAttribute('aria-label', 'Review shading mode');
  for (const [label, val] of [['Livery','livery'],['Wireframe','wire'],['Clay','clay'],['Silhouette','silhouette']]) {
    modeSel.appendChild(opt(label, val));
  }
  modeSel.addEventListener('change', () => mode(modeSel.value));
  bar.appendChild(modeSel);
  if(new URLSearchParams(location.search).get("view")==="wire"){
    modeSel.value="wire";
    mode("wire");
  }

  const stage = document.getElementById('stage');
  if (stage) {
    stage.appendChild(bar);
  } else {
    console.warn('[review] #stage not found — controls not mounted');
  }
  return setPresets;
}
