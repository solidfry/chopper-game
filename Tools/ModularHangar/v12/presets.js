// Visible preset buttons replacing the old Build-preset select.
// setupReview(presets, factory, mode) — same signature as v10.4 review module.
export function setupReview(presets, factory, mode) {
  const s = document.createElement('style');
  s.textContent = `
    #stage .rv-bar{position:absolute;left:4%;right:4%;display:flex;align-items:center;gap:6px;z-index:10;pointer-events:auto;flex-wrap:wrap;container-type:inline-size}
    .rv-bar button{border:1px solid var(--line);background:var(--deep);color:var(--text);font:600 11px "Kode Mono",monospace;letter-spacing:.3px;text-transform:uppercase;border-radius:0;min-height:32px;padding:0 9px;cursor:pointer;white-space:nowrap}
    .rv-bar button:hover{border-color:var(--accent);color:var(--accent)}
    .rv-bar button:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
    .rv-bar button[aria-pressed=true]{background:var(--accent);border-color:var(--accent);color:#061813}
    .rv-bar select{margin-left:auto;min-height:32px;max-width:105px}
    .rv-bar .skid{border-style:dashed}
    @container (max-width:615px){
      .rv-bar button{font-size:10px;padding:0 5px;min-height:28px;letter-spacing:0}
      #stage .rv-bar select{min-height:28px;font-size:10px;max-width:86px}
    }
    @media(max-width:620px){#stage .rv-bar{left:3%;right:3%;gap:4px}}
    @container (max-width:360px){
      .rv-bar button{font-size:9px;padding:0 4px}
      .rv-bar select{margin-left:0}
    }
  `;
  document.head.appendChild(s);

  const bar = document.createElement('div');
  bar.className = 'rv-bar';
  bar.setAttribute('role', 'toolbar');
  bar.setAttribute('aria-label', 'Review controls — factory switch replaces parts and paint');

  let buttons = [];

  function syncButtons(index) {
    for (let i = 0; i < buttons.length; i++) {
      buttons[i].setAttribute('aria-pressed', String(Number(buttons[i].dataset.preset) === index));
    }
  }

  function setPresets(newPresets) {
    for (const b of buttons) b.remove();
    buttons = [];
    const frag = document.createDocumentFragment();

    const ordered=newPresets.map((p,i)=>({...p,i})).sort((a,b)=>Number(b.group==="Factory")-Number(a.group==="Factory"));
    ordered.forEach(({ name, group, i }) => {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.dataset.preset = String(i);
      btn.textContent = name;
      btn.setAttribute('aria-pressed', 'false');
      if(group!=="Factory")btn.className="skid";
      btn.title = group+" · "+name+" · Load parts and paint";
      btn.addEventListener('click', () => {
        factory(i,true);
      });
      frag.appendChild(btn);
      buttons.push(btn);
    });

    bar.prepend(frag);
  }
  setPresets.active = (index) => syncButtons(index);

  setPresets(presets);
  const modeSel = document.createElement('select');
  modeSel.setAttribute('aria-label', 'Review shading mode');
  for (const [label, val] of [['Livery','livery'],['Wireframe','wire'],['Clay','clay'],['Silhouette','silhouette']]) {
    const o = document.createElement('option');
    o.value = val;
    o.textContent = label;
    modeSel.appendChild(o);
  }
  modeSel.addEventListener('change', () => mode(modeSel.value));
  bar.appendChild(modeSel);

  const q = new URLSearchParams(location.search).get('view');
  if (q && [...modeSel.options].some(o=>o.value===q)) {
    modeSel.value = q;
    mode(q);
  }

  const stage = document.getElementById('stage');
  if (stage) {
    stage.appendChild(bar);
  } else {
    console.warn('[review] #stage not found — controls not mounted');
  }
  return setPresets;
}
