export function setupWearPreview(onPreview) {
  const slider = document.querySelector('[data-wear]');
  const wrap = document.createElement('div');
  wrap.setAttribute('role', 'group');
  wrap.setAttribute('aria-label', 'Wear preview');
  wrap.style.cssText = 'display:flex;gap:4px;margin-top:6px';
  const states = [['Clean',0], ['As set',null], ['Worn',1]];
  let active;
  function select(value) {
    if (value === active) return;
    active = value;
    buttons.forEach((button, i) => {
      const on = value === states[i][1];
      button.setAttribute('aria-pressed', String(on));
      button.style.borderColor = on ? 'var(--accent)' : 'var(--line)';
      button.style.color = on ? 'var(--accent)' : 'inherit';
    });
    onPreview(value);
  }
  const buttons = states.map(([text,value]) => {
    const button = document.createElement('button');
    button.type = 'button';
    button.textContent = text;
    button.style.cssText = 'flex:1;background:transparent;border:1px solid var(--line);font:inherit;padding:5px 3px';
    button.addEventListener('click', () => select(value));
    wrap.appendChild(button);
    return button;
  });
  slider.closest('label').after(wrap);
  const reset = () => select(null);
  reset();
  slider.addEventListener('input', reset);
  const panel = document.getElementById('livery-panel');
  new MutationObserver(() => {
    if (panel.hidden) reset();
  }).observe(panel, { attributes:true, attributeFilter:['hidden'] });
  return reset;
}
