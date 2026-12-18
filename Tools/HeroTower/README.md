# Meridian 9 Spire

An original hard-surface cyberpunk skyscraper built directly in Blender with scripted geometry. This is a standalone hero
asset for visual review and reuse. It does not change the current City01 or City04 layouts.

![Meridian 9 at night](previews/hero_night.png)

## Asset sheet

| Item | Value |
|---|---:|
| Height | 369.8 m |
| Plot footprint | 104 x 88 m |
| LOD0 | 14,056 triangles |
| LOD1 | 5,236 triangles |
| LOD2 | 392 triangles |
| Material | One palette material, HeroTower_Kit |
| Colliders | 15 box proxies |
| Gameplay marker | One RoofPad, radius 9.96 m |
| Source | generate.py |
| Blender scene | HeroTower.blend |
| Unity exchange mesh | exports/HeroTower.fbx |
| Manifest | exports/HeroTower.manifest.json |

## Design

Meridian 9 is an asymmetric corporate arcology with a stepped structural profile.

- A layered chamfered podium carries a recessed glass lobby, deep entrance canopy, corner buttresses, rooftop plant and
  an orange-lit service core.
- The lower shaft uses four exposed mega-columns, raised floor spandrels, deep mullions, recessed glazing, mechanical
  louver floors and chevron outriggers.
- The central transfer belt cantilevers around both shafts. An east-side landing deck projects from it with a visible H,
  perimeter rails, hazard markings and diagonal support struts.
- The upper shaft has a continuous diagonal structural spine, a right-face diamond exoskeleton, a left-side pipe spine,
  maintenance terrace, rear equipment pods and a large illuminated M9 billboard.
- The crown uses a flared collar, glazed lantern, asymmetric tapered blades, flying buttresses, a tapered central spire,
  luminous collars, antennas and obstruction beacons.

The lighting is deliberately restrained. Cool-white service lines trace the exoskeleton and crown. Muted burgundy is
kept to the billboard, warning slots and a few secondary edges. Warm sodium light is concentrated at windows, the
landing deck and the street floor. The review renders use soft bloom, dimmer context buildings and neutral human
mannequins so the architecture carries the image.

The model uses mostly hard-surface construction rather than global bevel or boolean modifiers. Major silhouettes use
chamfered extrusions. Facades use layered ribs, mullions and inset panel quads. Small mechanical details use simple boxes
and cylinders. This keeps the shape crisp while holding a three-LOD budget.

## Footprint

The current plan widens the original design by 22 percent and deepens it by 20 percent without changing the height.
This gives the shafts more plausible floor plates for a mixed-use supertall.

| Section | Current footprint |
|---|---:|
| Base plinth | 68.32 x 55.20 m |
| Podium | 56.12 x 43.20 m |
| Lower shaft | 43.92 x 36.00 m |
| Transfer belt | 54.90 x 45.60 m |
| Upper shaft | 36.60 x 30.00 m |
| Crown lantern | 24.40 x 20.40 m |

The chamfered lower floor plate is about 1,534 square metres. The upper shaft floor plate is about 1,062 square metres.
The landing deck is 26.84 x 22.80 m and stays inside the declared 104 m plot width.

## Performance choices

- One shared palette material covers the entire tower. The three maps sit in exports/Textures and use the same swatch
  layout as PartForge and CityForge.
- LOD0 has the full facade rhythm, structural braces, pipes and greebles.
- LOD1 keeps the main volumes, larger glazing bays, major braces, signs and crown silhouette at 37 percent of LOD0.
- LOD2 keeps the readable mass, belt, landing deck, blades and spire in 392 triangles.
- Geometry is generated from clean closed prisms, boxes, cylinders and tapered lofts. No modifier stack is required at
  runtime.
- The 15 collider proxies are exported in the manifest. The landing pad marker uses CityForge's RoofPad convention.
- The script writes a vertex-colour Wear mask with the CityForge baker. The preview material uses the same palette and
  wear logic as the city buildings.

## Review renders

| View | Image |
|---|---|
| Night hero | [hero_night.png](previews/hero_night.png) |
| Day hero | [hero_day.png](previews/hero_day.png) |
| Street scale | [street_night.png](previews/street_night.png) |
| Crown detail | [crown_night.png](previews/crown_night.png) |
| Rear and service side | [rear_night.png](previews/rear_night.png) |
| LOD comparison | [lods.png](previews/lods.png) |
| Human scale at the entrance | [human_scale_night.png](previews/human_scale_night.png) |
| Human scale and height comparison | [human_vs_tower.png](previews/human_vs_tower.png) |

## Human scale

The review stage includes angular 1.8 m mannequins. They are render-only helpers and are excluded from the FBX.

- The 369.8 m spire is about 205 times the height of a 1.8 m person.
- The 23.6 m podium is about 13 times human height.
- The landing-deck surface at 129.4 m is about 72 times human height.
- Three people fit comfortably beneath the entrance canopy, and the 12.8 m lobby glazing reads as a multi-storey space
  beside them.

The entrance render places three mannequins on the plaza beside an exact 1.8 m dimension gauge. The elevation render
shows the full tower with a callout for the tiny human figure and horizontal markers at the podium, landing deck and
spire.

## Rebuild

Run from the repository root:

```powershell
& 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe' --background --factory-startup --python-exit-code 1 -P Tools/HeroTower/generate.py
```

Skip renders while iterating on geometry:

```powershell
& 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe' --background --factory-startup --python-exit-code 1 -P Tools/HeroTower/generate.py -- --no-render
```

The generator rebuilds HeroTower.blend, HeroTower.fbx, the palette textures, manifest and all eight review renders. It
fails if any LOD exceeds its triangle budget.

## Unity handoff

The FBX follows the CityForge convention. LOD0, LOD1 and LOD2 use the object names HeroTower_LOD0 through
HeroTower_LOD2. Marker empties sit under LOD0. The manifest supplies collider centres and sizes, the RoofPad marker,
the palette maps and the suggested LOD screen heights.

The building can be added as a CityForge hero building or placed directly into a map. The generated map layouts were not
edited for this review asset.

## Script versus Blender MCP

Scripted Blender was the stronger choice for this asset. Repeated floor modules, mirrored details, exact LOD variants,
collider proxies, palette UVs and export naming are deterministic and easy to tune in one file. The script also makes
the complete model reproducible in a few seconds.

Blender MCP is more useful for live viewport inspection, hand adjustments and checking a selected object's transforms.
A combined workflow works well later. Use the script for structure, LODs, export and repeatable details. Use MCP for
render framing checks or small final composition adjustments.

