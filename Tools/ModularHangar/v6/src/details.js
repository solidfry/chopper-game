export function setupDetailControls(panel, slots, get, change) {
  const section = document.createElement('div');
  section.className = 'livery-section';

  const h3 = document.createElement('h3');
  h3.textContent = 'Surface design';
  section.appendChild(h3);

  // Pattern select
  const patLabel = document.createElement('label');
  patLabel.textContent = 'Pattern';
  const patSel = document.createElement('select');
  patSel.setAttribute('data-pattern', '');
  ['plain','pinstripe','rally','shard'].forEach(v => {
    const opt = document.createElement('option');
    opt.value = v;
    opt.textContent = v.charAt(0).toUpperCase() + v.slice(1);
    patSel.appendChild(opt);
  });
  patLabel.appendChild(patSel);
  section.appendChild(patLabel);

  // Trim select
  const trimLabel = document.createElement('label');
  trimLabel.textContent = 'Tail trim';
  const trimSel = document.createElement('select');
  trimSel.setAttribute('data-trim', '');
  ['factory','sport','utility'].forEach(v => {
    const opt = document.createElement('option');
    opt.value = v;
    opt.textContent = v.charAt(0).toUpperCase() + v.slice(1);
    trimSel.appendChild(opt);
  });
  trimLabel.appendChild(trimSel);
  section.appendChild(trimLabel);

  // Slot selector
  const slotLabel = document.createElement('label');
  slotLabel.textContent = 'Component';
  const slotSel = document.createElement('select');
  slotSel.setAttribute('data-target', '');
  slots.forEach(s => {
    const opt = document.createElement('option');
    opt.value = s.id;
    opt.textContent = s.name;
    slotSel.appendChild(opt);
  });
  slotLabel.appendChild(slotSel);
  section.appendChild(slotLabel);

  // Finish selector
  const finLabel = document.createElement('label');
  finLabel.textContent = 'Finish';
  const finSel = document.createElement('select');
  finSel.setAttribute('data-finish', '');
  ['factory','matte','satin','gloss'].forEach(v => {
    const opt = document.createElement('option');
    opt.value = v;
    opt.textContent = v.charAt(0).toUpperCase() + v.slice(1);
    finSel.appendChild(opt);
  });
  finLabel.appendChild(finSel);
  section.appendChild(finLabel);

  const grid = document.createElement('div');
  grid.className = 'color-grid surface-design';
  grid.append(patLabel, trimLabel, slotLabel, finLabel);
  section.appendChild(grid);
  // Insert before the schemes livery-section
  const schemesEl = panel.querySelector('[data-schemes]');
  if (schemesEl) {
    const schemesSection = schemesEl.closest('.livery-section');
    panel.insertBefore(section, schemesSection);
  } else {
    panel.appendChild(section);
  }

  function sync() {
    const state = get();
    patSel.value = state.pattern || 'plain';
    trimSel.value = state.trim || 'factory';

    // Keep selected target if still valid, otherwise default to first slot
    const currentTarget = slotSel.value;
    const targetExists = slots.some(s => s.id === currentTarget);
    if (!targetExists && slots.length) {
      slotSel.value = slots[0].id;
    }

    // Update finish for current target slot
    const tid = slotSel.value;
    const finishes = state.finishes || {};
    
    finSel.value = finishes[tid] || 'factory';
  }

  patSel.addEventListener('change', () => {
    change({ ...get(), pattern: patSel.value });
    sync();
  });

  trimSel.addEventListener('change', () => {
    change({ ...get(), trim: trimSel.value });
    sync();
  });

  slotSel.addEventListener('change', () => {
    sync();
  });

  finSel.addEventListener('change', () => {
    const tid = slotSel.value;
    const finishes = { ...(get().finishes || {}) };
    const val = finSel.value;
    if (val === 'factory') {
      delete finishes[tid];
    } else {
      finishes[tid] = val;
    }
    change({ ...get(), finishes });
    sync();
  });

  return sync;
}