# HANGAR//SYS | V6 terminal preview

[Launch locally](http://127.0.0.1:8765/v6/) or open [index.html](index.html) offline. [Read the cosmetic expansion plan](PLAN.md).

Use the top bar to change the display between Console Green, Phosphor Amber, Night Violet and White Phosphor. This setting persists in the browser independently of paint, factory presets and exported builds. Try [Swift](index.html#swift) and [Hauler](index.html#hauler) with Livery open. The preview still uses V5's tail-only trim and schema 5. Its local saves use a separate preview key.

The preview keeps the three-column assembly layout. [terminal.css](terminal.css) contains the terminal styling, [layout.css](layout.css) adapts the controls for smaller displays, and [theme.mjs](theme.mjs) reads four named palettes from the game's TerminalColours.uss and embeds unmodified Karnivore Lite, Karnivore Bold and Kode Mono Regular in display.css. The source files in Unity are read only.

Run the following in this folder to rebuild and test. Dependencies come from the parent hangar package. The preview reads V5's catalog, manifest and GLBs during development. The output runs offline using the local HTML, CSS and bundled JavaScript.

```powershell
node build.mjs
node verify.mjs
```

