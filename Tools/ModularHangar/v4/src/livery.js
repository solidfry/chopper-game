import {setupDetailControls} from "./details.js";
import {factoryFinish} from "./finish.js";
const schemes = [
  {name:"Ember", primary:"#ff7539", secondary:"#202a36", accent:"#f4c46a"},
  {name:"Arctic", primary:"#dceaf4", secondary:"#263f56", accent:"#35c8e8"},
  {name:"Rescue", primary:"#ed542e", secondary:"#242933", accent:"#f2d34f"},
  {name:"Olive", primary:"#84966a", secondary:"#30342f", accent:"#e4b65e"},
  {name:"Night", primary:"#596982", secondary:"#171b25", accent:"#c083f3"},
  {name:"Sand", primary:"#c9a879", secondary:"#39404a", accent:"#e87e52"}
];

const escapeAttr = value => String(value).replace(/[&"<>]/g, c => ({"&":"&amp;","\"":"&quot;","<":"&lt;",">":"&gt;"}[c]));
const validColor = value => /^#[0-9a-f]{6}$/i.test(value) ? value : "#808080";

/** Mount the livery and factory build controls. Returns a UI refresh callback. */
export function setupLivery({slots, get, change, factory, makerIndex}) {
  const panel = document.querySelector("#livery-panel");
  const opener = document.querySelector("#livery-open");
  const inspector = document.querySelector(".inspector");
  if (!panel || !opener || !inspector) throw new Error("Livery panel markup is missing");
  panel.innerHTML = `
    <div class="livery-head"><h2 id="livery-title">Livery &amp; factory</h2><button class="livery-close" type="button" data-close>Back to parts</button></div>
    <div class="livery-section"><h3>Factory build</h3><label>Complete aircraft<select data-factory aria-label="Choose a factory build"><option value="">Select a factory build</option><option value="0">Arcus</option><option value="1">Switchyard</option></select></label></div>
    <div class="livery-section"><h3>Paint schemes</h3><div class="scheme-list" data-schemes></div></div>
    <div class="livery-section"><h3>Paint colors</h3><div class="color-grid">
      <label class="color-field">Primary<input type="color" data-color="primary" aria-label="Primary paint color"></label>
      <label class="color-field">Secondary<input type="color" data-color="secondary" aria-label="Secondary paint color"></label>
      <label class="color-field">Accent<input type="color" data-color="accent" aria-label="Accent paint color"></label>
    </div></div>
    <div class="livery-section"><h3>Finish &amp; markings</h3>
      <label>Wear <output data-wear-output></output><input type="range" min="0" max="1" step="0.01" data-wear aria-label="Paint wear"></label>
      <div class="color-grid" style="margin-top:12px"><label>Fleet number<input type="text" inputmode="numeric" maxlength="3" pattern="[0-9]{1,3}" data-number aria-label="One to three digit fleet number"></label>
      <label>Decal style<select data-decal aria-label="Decal style"><option value="bars">Bars</option><option value="chevron">Chevron</option><option value="none">None</option></select></label></div>
    </div>
    <div class="livery-section"><h3>Slot primary overrides</h3><div data-overrides></div><div class="livery-status" aria-live="polite"></div></div>
    <div class="livery-actions"><button type="button" data-reset>Reset livery</button></div>`;

  const syncDetails = setupDetailControls(panel, slots, get, change);
  const schemesHost = panel.querySelector("[data-schemes]");
  for (const scheme of schemes) {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "scheme-button";
    button.setAttribute("aria-label", `${scheme.name} paint scheme`);
    button.innerHTML = `<span>${scheme.name}</span><span class="scheme-dots" aria-hidden="true">${[scheme.primary,scheme.secondary,scheme.accent].map(c=>`<i style="background:${c}"></i>`).join("")}</span>`;
    button.addEventListener("click", () => {
      const state = {...get(), ...scheme, overrides:{}};
      change(state);
      sync();
    });
    schemesHost.append(button);
  }

  function close() {
    panel.hidden = true;
    inspector.classList.remove("livery-open");
    opener.setAttribute("aria-expanded", "false");
    opener.focus();
  }
  opener.addEventListener("click", () => {
    panel.hidden = false;
    inspector.classList.add("livery-open");
    opener.setAttribute("aria-expanded", "true");
    panel.querySelector("[data-close]").focus();
  });
  panel.querySelector("[data-close]").addEventListener("click", close);
  panel.addEventListener("keydown", e => { if (e.key === "Escape") close(); });

  for (const input of panel.querySelectorAll("[data-color]")) {
    input.addEventListener("input", () => {
      change({...get(), [input.dataset.color]:input.value});
      sync();
    });
  }
  panel.querySelector("[data-wear]").addEventListener("input", e => { change({...get(), wear:Number(e.target.value)}); sync(); });
  panel.querySelector("[data-number]").addEventListener("input", e => {
    e.target.value = e.target.value.replace(/\D/g, "").slice(0,3);
    change({...get(), number:e.target.value}); sync();
  });
  panel.querySelector("[data-decal]").addEventListener("change", e => { change({...get(), decal:e.target.value}); sync(); });
  panel.querySelector("[data-factory]").addEventListener("change", e => {
    if (e.target.value !== "") factory(Number(e.target.value));
    e.target.value="";
  });
  panel.querySelector("[data-reset]").addEventListener("click", () => {
    change(factoryFinish(makerIndex()));
    panel.querySelector("[data-factory]").value = "";
    sync();
  });

  function sync() {
    syncDetails();
    const state = get();
    for (const input of panel.querySelectorAll("[data-color]")) input.value = validColor(state[input.dataset.color]);
    const wear = Number.isFinite(Number(state.wear)) ? Math.max(0,Math.min(1,Number(state.wear))) : 0.35;
    panel.querySelector("[data-wear]").value = String(wear);
    panel.querySelector("[data-wear-output]").textContent = `${Math.round(wear*100)}%`;
    panel.querySelector("[data-number]").value = String(state.number ?? "").replace(/\D/g,"").slice(0,3);
    panel.querySelector("[data-decal]").value = ["bars","chevron","none"].includes(state.decal) ? state.decal : "bars";
    const host = panel.querySelector("[data-overrides]");
    host.replaceChildren();
    for (const slot of slots) {
      const id = String(slot.id);
      const row = document.createElement("div");
      row.className = "override-row";
      const label = document.createElement("label");
      label.textContent = slot.name || id;
      label.htmlFor = `override-${id}`;
      const color = document.createElement("input");
      color.type = "color"; color.id = `override-${id}`; color.value = validColor(state.overrides?.[id] || state.primary);
      color.setAttribute("aria-label", `${slot.name || id} primary override`);
      color.addEventListener("input", () => { change({...get(),overrides:{...get().overrides,[id]:color.value}}); clear.disabled=false; });
      const clear = document.createElement("button");
      clear.type = "button"; clear.textContent = "Clear"; clear.disabled = !state.overrides?.[id];
      clear.setAttribute("aria-label", `Clear ${slot.name || id} primary override`);
      clear.addEventListener("click", () => { const overrides={...get().overrides}; delete overrides[id]; change({...get(),overrides}); sync(); });
      row.append(label,color,clear); host.append(row);
    }
    panel.querySelector("[data-schemes]").querySelectorAll("button").forEach((button,i)=>{
      const s=schemes[i]; button.setAttribute("aria-pressed",state.primary===s.primary&&state.secondary===s.secondary&&state.accent===s.accent);
    });
  }
  sync();
  return sync;
}
