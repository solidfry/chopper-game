# Modular Hangar V9.5

[Profile comparison](Tails.jpg) / [Rear and overhead views](Plan.jpg) / [Wireframe](Wire.jpg) / [20 complete assemblies](Swaps.jpg)

Five tails change in this release. Select the Tail slot on a factory preset to swap the assembly. Sport and Utility remain independent trim options. The browser uses the V9.5 save key.

| Preset | Tail | Geometry change | Triangles before / after |
| --- | --- | --- | --- |
| [Corvid Assault](index.html?class=assault#assault) | High fin | Wide fin root, clipped crown, wider stabilisers, shorter service doors and a seated hub | 2,932 / 3,422 |
| [Vanta Needle](index.html?class=scout#needle) | Quill | Deeper spar, low swept fin with a clipped edge and a single diagonal paint accent | 1,108 / 780 |
| [Vanta Harrow](index.html?class=gunship#harrow) | Spine | Stepped shoulder, taller fin and two small swept stabilisers | 1,108 / 1,516 |
| [Arcus Aegis](index.html?class=assault#aegis) | Twin fins | Taller canted fins on a wider stabiliser, dark tip bands and longer fan supports | 2,438 / 3,418 |
| [Vanta Cargo](index.html?class=lifter#cargo) | Twin fins | Outboard side beams, deeper fork and taller fins with a level central deck | 2,060 / 1,720 |

Counts exclude optional trim. The comparison script renders the actual browser assets. In the swap sheet the columns use each host's factory equipment and paint. Each row swaps only the tail.

## Source and verification

Run these commands from this folder with the parent Node dependencies, Blender 5.2 and Edge installed. The generator reads the V9.4.1 kits and V8 form helpers. Each Blender scene contains the revised tails and their trim. The exported browser kits include the retained parts.

~~~powershell
$blender = 'C:/Program Files/Blender Foundation/Blender 5.2/blender.exe'
foreach ($id in 'scout','gunship','assault','lifter') {
    & $blender --background --factory-startup -t 4 --python-exit-code 1 -P generate.py -- $id
}
node build.mjs
python -B sections.py ../v9.4.1 .
node verify.mjs --compare-v941
foreach ($mode in 'detail','plan','wire','mixed') {
    node compare.mjs $mode
}
~~~

The Blender export checks each revised tail for disconnected geometry and checks both trim variants against all hosts. The comparison checks the catalogues, mounts and stats, allowing changes to the five tails and their ten trim meshes. Tail sockets, core models and the game's wireframe parameters remain unchanged. The class checks cover contact and rotor clearance. They do not test animation in Unity.
