"""
Military flight deck: the instrument panel, glare shield, side consoles, footwell and controls round the pilot's eye.

Built the way the real ones are: a dark structure, and on it separate equipment plates, each with its own gap, four
quarter-turn fasteners, printed title and controls. No seam is drawn: every line is the edge of a part. Titles are
recorded on the builder (`b.legends`) and printed by the texture stage (interior.py), so they always sit on their plate.

Round it is an armoured shell of big facets: side walls, wraparound hood, console bolsters, display frames with cut
corners. The game hides the hull in the cockpit view, so this shell must close the cockpit by itself.

All positions are relative to the pilot's eye (x right, y up, z forward, metres). `low` is the open-view layout (Scout):
the same deck, lower and with smaller displays.
"""
import math

from mathutils import Vector

from .geo import rot_x, rot_y

CHAMFER = 0.005       # widest edge chamfer: machined parts, not cushions
PLATE = 0.006         # equipment plate thickness
GAP = 0.0015          # between neighbouring plates
RAIL = 0.172          # width of a console equipment plate
TITLE, LABEL = 0.0058, 0.0048   # height of printed capitals: legible from the pilot's eye
LEAN = 20.0           # instrument panel, degrees


def build(b, eye, rng, low=False, cabin=False):
    from . import parts
    _Deck(b, eye, rng, low, cabin, parts).build()


def wall_top(low):
    """Height of the side walls under the canopy: the canopy frame stands on them."""
    return -0.345 if low else -0.262


def outline(w, h, cuts):
    """Rectangle with its corners cut off (top left, top right, bottom right, bottom left): always eight points."""
    a, b, c, d = (max(cut, 0.0012) for cut in cuts)
    x, y = w / 2, h / 2
    return [(-x, y - a), (-x + a, y), (x - b, y), (x, y - b), (x, -y + c), (x - c, -y), (-x + d, -y), (-x, -y + d)]


class _Deck:
    def __init__(self, b, eye, rng, low, cabin, parts, fresh=True):
        self.b, self.eye, self.rng, self.low, self.k = b, Vector(eye), rng, low, parts
        self.C, self.cabin = parts.C, cabin
        if fresh:
            b.legends = []
        C = self.C
        self.frame, self.plate, self.metal = C("hull_dark"), C("carbon"), C("gunmetal")
        self.key, self.steel, self.rubber = C("hull_light"), C("steel"), C("rubber")
        self.glow, self.amber, self.alert, self.cyan = C("neon_green"), C("sodium"), C("warning"), C("neon_cyan")
        self.drop = -0.09 if low else 0.0
        self.deck = -0.315 + self.drop / 2     # console tops
        self.floor = -0.460 + self.drop        # top of the floor
        self.wall = wall_top(low)              # top of the side walls

    def P(self, x, y, z):
        return tuple(self.eye + Vector((x, y, z)))

    def box(self, x, y, z, size, swatch, rotation=None):
        self.b.box(self.P(x, y, z), size, swatch, rotation=rotation)

    def face(self, x, y, z, rotation):
        return self.k._Face(self.b, self.P(x, y, z), rotation)

    # -- building blocks --------------------------------------------------------------------------------------------

    def _ink(self, face, x, y, **item):
        self.b.legends.append(dict(at=face.at(x, y), x=tuple(face.rotation.col[0]), y=tuple(face.rotation.col[1]), **item))

    def slab(self, face, x, y, w, h, thick, swatch, bevel=0.003, cuts=(0, 0, 0, 0)):
        """A plate with cut corners and one wide facet round its top."""
        ring = lambda inset, up: [face.at(x + u, y + v, up) for u, v in  # noqa: E731
                                  outline(w - 2 * inset, h - 2 * inset, [cut - inset * 0.586 for cut in cuts])]
        self.b.raw_loft([ring(0, -0.001), ring(0, thick - bevel), ring(bevel, thick)], swatch)

    def stripes(self, face, x, y, half_x, half_y):
        """Printed danger stripes."""
        self._ink(face, x, y, stripes=(half_x, half_y), ink="hazard")

    def grille(self, face, x, y, cols, rows, radius=0.0062):
        """Hexagonal cooling holes, printed with their depth (interior.py)."""
        self._ink(face, x, y, hexes=(cols, rows, radius), ink="hole")

    def print(self, face, x, y, text, height=TITLE, ink="legend"):
        """A printed word centred on (x, y) of a face; height: of its capitals; ink: one of interior.INKS."""
        self._ink(face, x, y, text=text, height=height, ink=ink)

    def ticks(self, face, x, y, radius, start, sweep, count, major):
        """A printed scale: `count` ticks from `start` degrees clockwise over `sweep`, every `major`-th one long."""
        self._ink(face, x, y, ticks=(radius, start, sweep, count, major))

    def rule(self, face, x, y, half_x, half_y, gap=0.0):
        """A printed outline round a group, open for its title at the top."""
        self._ink(face, x, y, rect=(half_x, half_y, gap))

    def fastener(self, face, x, y, radius=0.0036):
        """Quarter-turn fastener: a steel head with a dark slot."""
        face.cylinder(x, y, 0.0014, radius, self.steel, segments=8)
        face.raised(0.0014).box(x, y, (radius * 1.5, 0.0009, 0.0006), self.rubber, spin=self.rng.uniform(0, 180))

    def equipment(self, face, x, y, w, h, title=None, swatch=None, fasteners=True):
        """An equipment plate on the structure; returns its own face, origin in its middle."""
        cut = min(0.015, h * 0.20)          # two opposite corners cut: the house style of the whole deck
        self.slab(face, x, y, w - GAP, h - GAP, PLATE - 0.001, self.plate if swatch is None else swatch,
                  min(0.003, h * 0.06), (0, cut, 0, cut))
        own = self.k._Face(self.b, face.at(x, y, PLATE - 0.001), face.rotation)
        if fasteners:
            fx, fy = w / 2 - 0.0075, h / 2 - 0.0075
            for sx in (-1, 1):
                for sy in ((-1, 1) if h > 0.035 else (0,)):
                    inset = cut * 0.36 if sx == sy else 0.0
                    self.fastener(own, sx * (fx - inset), sy * (fy - inset))
        if title:
            self.print(own, 0, h / 2 - 0.0078, title)
        return own

    @staticmethod
    def is_flat(face):
        """A console top: seen from over its far side, so a control hides what is printed beyond it."""
        return face.rotation.col[2].y < -0.7

    def toggle(self, face, x, y, label=None, guard=False, lamp=None, big=1.0):
        """Toggle switch: hex nut, bushing, bat lever; its label is printed above it (on a console: on the pilot's side)."""
        on = self.rng.random() < 0.6
        flat = self.is_flat(face)
        face.cylinder(x, y, 0.0026, 0.0062 * big, self.steel, segments=6)
        face.cylinder(x, y, 0.0062, 0.0038 * big, self.metal, segments=8)
        root, tip = face.at(x, y, 0.005), face.at(x, y + (0.0085 if on else -0.0085), 0.0215 * big)
        self.b.cylinder(root, tip, 0.0017, self.steel, segments=6, end_radius=0.0031)
        if guard:   # red flip guard: a channel over the lever, hinged at the top
            red = self.C("warhead")
            for side in (-1, 1):
                face.box(x + side * 0.0092, y, (0.0016, 0.027, 0.017), red)
            face.raised(0.016).box(x, y, (0.020, 0.027, 0.0018), red)
            face.box(x, y + 0.0155, (0.022, 0.005, 0.006), self.metal)
        if lamp is not None:
            face.box(x, y + (0.0185 if flat else -0.0185), (0.0085, 0.0052, 0.0026), lamp if on else self.C("glass"))
        if label:
            self.print(face, x, y + (0.0235 if guard else 0.0165) * (-1 if flat else 1), label, LABEL)

    def knob(self, face, x, y, radius=0.0095, label=None, skirt=True):
        """Rotary: a skirt, a fluted barrel and a white pointer line."""
        if skirt:
            face.cylinder(x, y, 0.003, radius * 1.35, self.metal, segments=14)
        face.cylinder(x, y, 0.0155, radius, self.rubber, segments=14, end_radius=radius * 0.9)
        turn = self.rng.uniform(-110, 110)
        a = math.radians(90 + turn)
        face.raised(0.0155).box(x + math.cos(a) * radius * 0.45, y + math.sin(a) * radius * 0.45,
                                (radius * 0.85, 0.0014, 0.0008), self.C("missile"), spin=90 + turn)
        if label:
            self.print(face, x, y + (radius * 1.35 + 0.0055) * (-1 if self.is_flat(face) else 1), label, LABEL)

    def push(self, face, x, y, w, h, lit=None, label=None):
        """Push button in a dark surround; lit: the swatch of its lens."""
        if label:
            self.print(face.raised(0.0042), x, y, label, min(LABEL, h * 0.55), "dark")
        face.box(x, y, (w + 0.003, h + 0.003, 0.0016), self.rubber)
        face.box(x, y, (w, h, 0.0052), self.key if lit is None else lit)

    def keypad(self, face, x, y, cols, rows, pitch=0.0150):
        for row in range(rows):
            for col in range(cols):
                key = row * cols + col
                self.push(face, x + (col - (cols - 1) / 2) * pitch, y + ((rows - 1) / 2 - row) * pitch, 0.0112, 0.0108,
                          label="1234567890CLRENT"[key] if cols < 5 else "ABCDEFGHJKLMNPR"[key])

    def display(self, face, x, y, size, content, height=None, title=None):
        """Multi-function display: a deep cast bezel with the glass set back, five keys on every side, two rockers."""
        w, h = size, height or size
        rim, deep = 0.028, 0.019
        ow, oh = w + 2 * rim, h + 2 * rim
        ring = lambda ww, hh, cut, up: [face.at(x + u, y + v, up) for u, v in outline(ww, hh, [cut] * 4)]  # noqa: E731
        self.b.raw_loft([ring(ow, oh, 0.024, -0.001), ring(ow, oh, 0.024, deep - 0.009), ring(ow - 0.016, oh - 0.016, 0.0195, deep - 0.001),
                         ring(w + 0.010, h + 0.010, 0.006, deep - 0.001), ring(w, h, 0.003, 0.0022)], self.plate)
        face.box(x, y, (w + 0.002, h + 0.002, 0.004), self.C("glass"))
        glass = self.k._Face(self.b, face.at(x, y, 0.004 - 0.001), face.rotation)
        if not self.k._live(glass, w, h, content):
            self.k._screen_graphics(glass, w, h, content, self.glow, self.rng)
        top = face.raised(deep - 0.001)
        keys = 5 if w > 0.09 else 4
        for i in range(keys):
            t = (i - (keys - 1) / 2) / keys
            for side in (-1, 1):
                self.push(top, x + side * (w / 2 + 0.0125), y + t * h * 0.98, 0.0095, 0.0105)
                self.push(top, x + t * w * 0.98, y + side * (h / 2 + 0.0125), 0.0105, 0.0095)
        for sx in (-1, 1):
            for sy in (-1, 1):
                self.fastener(top, x + sx * (ow / 2 - 0.0172), y + sy * (oh / 2 - 0.0172), 0.0034)
        return ow, oh

    def dial(self, face, x, y, r, label=None, attitude=False):
        """Round standby instrument in a square case: a raised ring, glass set in, ticks and a needle."""
        face.box(x, y, (2.28 * r, 2.28 * r, 0.004), self.metal)
        centre = face.raised(0.003)
        centre.cylinder(x, y, 0.0026, r * 0.99, self.C("glass"), segments=20)
        for i in range(20):                                      # the ring, from short bars
            a = 2 * math.pi * (i + 0.5) / 20
            centre.box(x + math.cos(a) * r, y + math.sin(a) * r, (0.0040, 2 * math.pi * r / 20 * 1.04, 0.0075),
                       self.rubber, spin=math.degrees(a))
        dial = centre.raised(0.0026)
        if attitude:                                             # a ball: ground below the horizon, pitch lines, wings
            for i in range(5):
                low, high = -0.80 + i * 0.16, -0.80 + (i + 1) * 0.16
                dial.box(x, y + r * (low + high) / 2, (2 * r * math.sqrt(0.86 ** 2 - max(low ** 2, high ** 2) * 0.98), r * 0.162, 0.0016),
                         self.C("primer"))
            self.ticks(dial, x, y, r * 0.88, 150, 120, 9, 4)
            for k in (0.2, 0.4):
                self._ink(dial, x, y + r * k, rect=(r * (0.12 + k * 0.4), 0.0002, 0.0))
            for side in (-1, 1):
                dial.box(x + side * r * 0.36, y, (r * 0.36, 0.0017, 0.0030), self.amber)
            dial.box(x, y, (0.0026, 0.0026, 0.0030), self.amber)
        else:
            self.ticks(dial, x, y, r * 0.90, 225, 270, 31, 5)
            for i, text in enumerate(("0", "4", "8", "12")):
                a = math.radians(225 - i * 90)
                self.print(dial, x + math.cos(a) * r * 0.54, y + math.sin(a) * r * 0.54, text, r * 0.155)
            for i in range(2):                                   # the red line
                a = math.radians(-27 - i * 12)
                dial.box(x + math.cos(a) * r * 0.90, y + math.sin(a) * r * 0.90, (r * 0.08, r * 0.17, 0.0012), self.alert,
                         spin=math.degrees(a))
            a = math.radians(self.rng.uniform(60, 170))
            dial.raised(0.0006).box(x + math.cos(a) * r * 0.28, y + math.sin(a) * r * 0.28, (r * 0.80, 0.0016, 0.0009),
                                    self.amber, spin=math.degrees(a))
            dial.cylinder(x, y, 0.0024, r * 0.12, self.rubber, segments=8)
        for sx in (-1, 1):
            for sy in (-1, 1):
                self.fastener(face.raised(0.003), x + sx * r * 0.96, y + sy * r * 0.96, 0.0022)
        if label:
            self.print(dial, x, y - r * 0.50, label, r * 0.16)

    def window(self, face, x, y, w, text):
        """Lit readout behind a framed window."""
        face.box(x, y, (w, 0.0165, 0.0042), self.rubber)
        glass = face.raised(0.0036)
        glass.box(x, y, (w - 0.005, 0.0118, 0.0012), self.C("glass"))
        self.print(glass.raised(0.0004), x, y, text, 0.0074, "lit")

    # -- the deck ---------------------------------------------------------------------------------------------------

    def build(self):
        self.structure()
        self.instrument_panel()
        self.glare_shield()
        self.left_console()
        self.right_console()
        self.pedestal()
        self.footwell()
        self.side_walls()
        self.wing_pods()
        if self.cabin:
            self.overhead()

    def structure(self):
        deck, frame = self.deck, self.frame
        self.box(0, self.floor - 0.015, -0.10, (0.72, 0.03, 1.5), frame)                                   # floor
        floor = self.face(0, self.floor, 0, self.k.FACE_UP)
        for z0, z1 in ((-0.62, -0.30), (-0.30, 0.02), (0.02, 0.36)):                            # bolted tread plates
            for side in (-1, 1):
                plate = self.equipment(floor, side * 0.121, (z0 + z1) / 2, 0.238, z1 - z0, swatch=self.metal)
                for k in (-0.5, 0.0, 0.5):
                    for edge in (-1, 1):
                        self.fastener(plate, edge * 0.1115, k * (z1 - z0) * 0.6)
        for side in (-1, 1):
            # Console: a faceted bolster towards the pilot that flares over the kick panels; it runs on into the dash,
            # and turns out there to leave the panel's corner free.
            sections = []
            for z, out in ((-0.80, 0.0), (0.405, 0.0), (0.478, 0.070), (0.62, 0.070)):
                ring = [(0.250 + out, self.floor - 0.01), (0.250 + out, deck - 0.085), (0.230 + out, deck - 0.055), (0.230 + out, deck - 0.016),
                        (0.2465 + out, deck + 0.011), (0.2575 + out, deck + 0.011), (0.2650 + out, deck - 0.0005), (0.446, deck - 0.0005),
                        (0.446, self.floor - 0.01)]
                sections.append([self.P(side * x, y, z) for x, y in ring])
            self.b.raw_loft(sections, frame)
            for i in range(5):                                  # light line in the bolster's edge, in short runs
                self.box(side * 0.2520, deck + 0.0108, -0.655 + i * 0.235, (0.0026, 0.0016, 0.205), self.amber)
            # Side of the console: access panels between ribs, one with a map pocket.
            inner = self.face(side * 0.250, 0, 0, self.k._basis((0, 0, side), (0, 1, 0), (side, 0, 0)))
            tall = deck - 0.090 - self.floor - 0.005
            middle = (deck - 0.090 + self.floor + 0.005) / 2
            edges = (-0.78, -0.54, -0.30, -0.06, 0.16, 0.40)
            for i, (z0, z1) in enumerate(zip(edges, edges[1:])):
                x, w = side * (z0 + z1) / 2, z1 - z0
                panel = self.equipment(inner, x, middle, w - 0.016, tall, swatch=self.plate if i == 3 else self.metal)
                inner.box(side * z1, middle, (0.012, tall, 0.007), frame)
                if i == 3:                                                                       # map pocket
                    panel.box(0, -tall * 0.16, (w - 0.060, tall * 0.56, 0.014), self.rubber)
                    panel.raised(0.013).box(0, tall * 0.10, (w - 0.060, 0.006, 0.003), self.steel)

    def panel_face(self):
        """The instrument panel's front: x right, y up the panel, out to the pilot."""
        lean = math.radians(LEAN)
        y_axis = Vector((0, math.cos(lean), math.sin(lean)))
        return self.face(0, -0.300 + self.drop, 0.505, self.k._basis((1, 0, 0), y_axis, Vector((1, 0, 0)).cross(y_axis)))

    def instrument_panel(self):
        face = self.panel_face()
        half = 0.356
        face.box(0, -0.007, (2 * half, 0.254, 0.012), self.frame, lift=-0.012)                        # the panel itself
        base = face
        if self.cabin:
            return self.cabin_panel(face)
        size = 0.112 if self.low else 0.128
        off = 0.213
        for side, content in ((-1, "horizon"), (1, "radar")):
            self.display(base, side * off, 0.018, size, content)
        # Above and between the displays: up-front readouts, the standby dials, engine keys.
        top = self.equipment(base, 0, 0.093, 0.236, 0.058)
        for x, text, value in ((-0.061, "COMM", "251.40"), (0.0, "SQUAWK", "4 7 2 1"), (0.061, "NAV", "113.65")):
            self.window(top, x, -0.0045, 0.054, value)
            self.print(top, x, 0.0118, text, LABEL)
        for side, lit, text in ((-1, self.amber, "CAUT"), (1, self.alert, "WARN")):
            self.push(top, side * 0.1015, -0.0045, 0.0165, 0.0125, lit)
            self.print(top, side * 0.1015, 0.0118, text, 0.0042)
        dials = self.equipment(base, 0, 0.023, 0.236, 0.080)
        for x, r, text in ((-0.074, 0.026, "TRQ"), (0.0, 0.029, "ATT"), (0.074, 0.026, "RPM")):
            self.dial(dials, x, 0.001, r, text if text != "ATT" else None, attitude=text == "ATT")
        # Bottom row: one plate under each display, the master arm in the middle.
        arm = self.equipment(base, 0, -0.054, 0.236, 0.072, "MASTER ARM")
        for i, text in enumerate(("SAFE", "GUN", "RKT", "MSL")):
            self.toggle(arm, -0.060 + i * 0.040, -0.009, text, guard=i in (0, 3), lamp=self.alert if i == 3 else self.amber)
        low_row = self.equipment(base, -off, -0.0995, 0.180, 0.050)
        for i, text in enumerate(("IGN", "ENG 1", "ENG 2", "FUEL", "APU")):
            self.toggle(low_row, -0.060 + i * 0.030, -0.006, text, lamp=self.glow)
        low_row = self.equipment(base, off, -0.0995, 0.180, 0.050)
        for i, text in enumerate(("GAIN", "LVL", "FOV")):
            self.knob(low_row, -0.056 + i * 0.036, -0.008, 0.0085, text)
        for i in range(2):
            self.push(low_row, 0.054, 0.004 - i * 0.018, 0.018, 0.0115, self.amber if i == 0 else None)
        fire = self.equipment(base, 0, -0.1105, 0.236, 0.036)
        for i in range(8):
            self.push(fire, -0.077 + i * 0.022, 0, 0.0185, 0.0135, (None, None, self.amber, None, None, self.alert, None, None)[i],
                      ("L", "R", "APU", "1", "2", "ARM", "TST", "RST")[i])
        for side in (-1, 1):                                                                       # outer strips: lamps
            strip = self.equipment(base, side * 0.3265, 0.026, 0.034, 0.170)
            for i in range(6):
                self.push(strip, 0, 0.052 - i * 0.0208, 0.0155, 0.0105,
                          self.amber if (i + (side > 0)) % 4 == 1 else self.glow if i == 4 else None)

    def cabin_panel(self, base):
        """Transport panel: a wide attitude display between two square ones, three engine dials under each side."""
        self.display(base, 0, 0.024, 0.200, "horizon", height=0.116)
        for side, content, names in ((-1, "radar", ("OIL", "TRQ", "N1")), (1, "bars", ("N2", "TGT", "FUEL"))):
            self.display(base, side * 0.214, 0.026, 0.112, content)
            dials = self.equipment(base, side * 0.214, -0.0965, 0.168, 0.074, fasteners=False)
            for i, text in enumerate(names):
                self.dial(dials, (i - 1) * 0.0545, 0, 0.0220, text)
            strip = self.equipment(base, side * 0.3285, 0.026, 0.050, 0.170)
            for i in range(6):
                self.push(strip, -side * 0.004, 0.052 - i * 0.0208, 0.0205, 0.0125, self.amber if i == 1 else self.glow if i == 4 else None,
                          ("AP", "HDG", "ALT", "NAV", "HOV", "VS")[i] if side < 0 else ("ICE", "LTS", "DR", "WIN", "HK", "TST")[i])
            lamps = self.equipment(base, side * 0.3285, -0.0925, 0.050, 0.060)
            self.push(lamps, -side * 0.004, 0.011, 0.024, 0.0155, self.alert if side > 0 else self.amber, "WARN" if side > 0 else "CAUT")
            self.push(lamps, -side * 0.004, -0.011, 0.024, 0.0155, None, "RST")
        arm = self.equipment(base, 0, -0.0985, 0.254, 0.070)
        for i, text in enumerate(("SAFE", "GUN", "RKT", "MSL", "JETT")):
            self.toggle(arm, -0.084 + i * 0.042, -0.009, text, guard=i in (0, 3, 4), lamp=self.alert if i > 2 else self.amber)

    def overhead(self):
        """Roof panel of the transport: breakers, switches and a readout, with a dome light and the roof spine."""
        self.k._beam(self.b, self.P(0, 0.335, 0.08), self.P(0, 0.335, -0.83), (0.30, 0.03), self.frame)
        roof = self.face(0, 0.318, -0.12, self.k.FACE_DOWN)                       # its y runs back, over the pilot's head
        panel = self.equipment(roof, 0, -0.110, 0.270, 0.100, "CIRCUIT BREAKERS")
        for row in range(2):
            for i in range(8):
                x, y = -0.1015 + i * 0.029, 0.010 - row * 0.030
                panel.cylinder(x, y, 0.0030, 0.0070, self.steel, segments=8)
                panel.cylinder(x, y, 0.0095, 0.0046, self.rubber, segments=8, cap=self.alert if (row, i) == (1, 5) else self.C("missile"))
        panel = self.equipment(roof, 0, -0.010, 0.270, 0.096, "ENGINE START")
        for i, text in enumerate(("APU", "ENG 1", "ENG 2", "BLEED", "PITOT", "WIPER")):
            self.toggle(panel, -0.1025 + i * 0.041, -0.008, text, guard=i in (1, 2), lamp=self.amber)
        self.box(0, 0.306, 0.02 - 0.36, (0.09, 0.020, 0.15), self.metal)
        self.box(0, 0.295, 0.02 - 0.36, (0.07, 0.004, 0.13), self.amber)          # dome light

    def hood_stations(self):
        """(x, pilot's edge z, top, lip height) across the hood. The top falls away from the eye, so only the pilot's
        edge bounds the view; its lip stays above the line from the eye to the top of the displays. The light deck's hood
        drops off at the sides for its open view."""
        if self.low:
            half = ((0.150, 0.462, -0.228, 0.030), (0.165, 0.470, -0.236, 0.024), (0.365, 0.462, -0.242, 0.024),
                    (0.50, 0.395, -0.318, 0.034), (0.64, 0.345, -0.430, 0.040))
        else:
            half = ((0.150, 0.462, -0.138, 0.032), (0.165, 0.470, -0.145, 0.026), (0.365, 0.462, -0.149, 0.026),
                    (0.50, 0.395, -0.190, 0.046), (0.64, 0.345, -0.300, 0.060))
        return [(-x, *rest) for x, *rest in reversed(half)] + list(half)

    def hood_top(self, x, z):
        """Height of the hood at (x, z)."""
        stations = self.hood_stations()
        for a, c in zip(stations, stations[1:]):
            if a[0] <= x <= c[0]:
                t = (x - a[0]) / (c[0] - a[0])
                near, top = a[1] + (c[1] - a[1]) * t, a[2] + (c[2] - a[2]) * t
                return top * max(1.0, z / (near + 0.03))
        raise ValueError(f"No hood at x {x}")

    def hood_face(self, x, z):
        """A face on the hood's sloping top."""
        fall = math.atan2(self.hood_top(x, z) - self.hood_top(x, z + 0.02), 0.02)
        y_axis = Vector((0, -math.sin(fall), math.cos(fall)))
        return self.face(x, self.hood_top(x, z), z, self.k._basis((1, 0, 0), y_axis, Vector((1, 0, 0)).cross(y_axis)))

    def glare_shield(self):
        """The hood: thick armour in five segments with a wide facet to the pilot, wrapped back onto the side walls."""
        stations = self.hood_stations()
        far = 0.665

        def ring(station, shrink=0.0):
            x, near, top, lip = station
            back = top * (far - 0.05) / (near + 0.03) - shrink
            near, top, lip = near + shrink, top - shrink, lip - shrink
            facet = min(0.020, lip * 0.62)
            return [self.P(x, y, z) for y, z in (
                (top - lip, near + 0.010), (top - lip + 0.006, near), (top - facet, near), (top, near + facet * 1.5), (back, far - 0.05),
                (back - 0.030, far), (back - 0.075, far), (back - 0.045, far - 0.06))]

        def between(a, c, t):
            return tuple(p + (q - p) * t for p, q in zip(a, c))

        self.b.raw_loft([ring(s, 0.0045) for s in stations], self.rubber)                             # core, seen in the gaps
        for a, c in zip(stations, stations[1:]):
            wide = c[0] - a[0]
            if wide < 0.03:
                continue
            gap = 0.0022 / wide
            self.b.raw_loft([ring(between(a, c, gap)), ring(between(a, c, 1 - gap))], self.plate)
        for a, c in zip(stations[2:], stations[3:-2]):                                              # eyebrow light
            if c[0] - a[0] > 0.03:
                ends = [self.P(x + s * 0.008, top - lip + 0.0015, near + 0.016) for (x, near, top, lip), s in ((a, 1), (c, -1))]
                self.k._beam(self.b, ends[0], ends[1], (0.005, 0.004), self.amber)
        for side in (-1, 1):
            vent = self.hood_face(side * 0.265, 0.570)                                               # demist slots
            for i in range(6):
                vent.box((i - 2.5) * 0.024, 0.0, (0.014, 0.046, 0.0050), self.rubber, spin=side * 24)
        crown = self.hood_face(0, 0.560)                                                             # sensor block on the middle
        self.slab(crown, 0, 0, 0.130, 0.070, 0.008, self.frame, 0.005, (0.018, 0.018, 0.018, 0.018))
        self.slab(crown.raised(0.007), 0, 0.004, 0.066, 0.030, 0.005, self.C("glass"), 0.003, (0.006,) * 4)
        for side in (-1, 1):
            crown.raised(0.007).box(side * 0.046, 0.004, (0.004, 0.026, 0.0026), self.amber)

    def side_walls(self):
        """Armoured walls from the consoles up to the canopy: segments with a wide facet to the pilot and a light line at
        their foot. Their tops fall away outwards, so only the crest bounds the view. The light deck has a low trim instead,
        for its view down to the sides; the others carry an elbow rest, cooling holes and armoured conduits."""
        deck, wall, low = self.deck, self.wall, self.low
        foot_y, crest, fall = (0.002, 0.468, 0.094) if low else (0.014, 0.488, 0.022)

        def ring(side, z, shrink=0.0):
            top = wall + 0.10 * max(0.0, (-0.52 - z) / 0.34) - shrink
            return [self.P(side * x, y, z) for x, y in (
                (0.4385 + shrink, self.floor - 0.02), (0.4385 + shrink, deck + foot_y), (0.4540 + shrink, deck + foot_y + 0.012),
                (crest + shrink, top), (0.585, top - fall), (0.620, top - fall - 0.050), (0.620, self.floor - 0.02))]

        edges = (-0.87, -0.56, -0.345, 0.02, 0.28, 0.66)
        for side in (-1, 1):
            self.b.raw_loft([ring(side, z, 0.005) for z in (-0.87, -0.52, 0.66)], self.rubber)               # core
            for i, (z0, z1) in enumerate(zip(edges, edges[1:])):
                cuts = [z0 + 0.002] + [z for z in (-0.52,) if z0 < z < z1] + [z1 - 0.002]
                self.b.raw_loft([ring(side, z) for z in cuts], self.frame if i != 2 else self.metal)
            foot = self.face(side * 0.4462, deck + foot_y + 0.0060, 0,
                             self.k._basis((0, 0, side), (0.79 * side, 0.613, 0), (side * 0.613, -0.79, 0)))
            for z0, z1 in ((-0.54, -0.36), (-0.33, 0.005), (0.035, 0.265)):                            # light line
                foot.box(side * (z0 + z1) / 2, 0, (z1 - z0 - 0.02, 0.0030, 0.0022), self.cyan)
            if low:
                continue
            tilt = math.atan2(fall, 0.585 - crest)                                                    # the wall's sloping top
            x_axis = Vector((math.cos(tilt), -side * math.sin(tilt), 0))
            middle = (crest + 0.585) / 2
            top = self.face(side * middle, wall - fall / 2, 0, self.k._basis(x_axis, (0, 0, 1), x_axis.cross(Vector((0, 0, 1)))))
            self.slab(top, 0, -0.165, 0.076, 0.300, 0.016, self.C("primer"), 0.010, (0.020,) * 4)       # elbow rest
            vent = self.equipment(top, 0, 0.068, 0.078, 0.092, swatch=self.metal)
            self.grille(vent, 0, 0, 4, 5)
            self.slab(top, 0, -0.450, 0.070, 0.130, 0.012, self.plate, 0.006, (0, 0.02, 0, 0.02))
            self.grille(top.raised(0.012), 0, -0.450, 4, 8)
            for k, (x, r) in enumerate(((0.602, 0.0085), (0.618, 0.0065))):                            # conduits with clamps
                y = wall - fall - 0.012 - k * 0.018
                self.b.tube([self.P(side * x, y, -0.50), self.P(side * x, y, 0.10), self.P(side * (x - 0.02), y, 0.36)], r,
                            (self.rubber, self.C("hazard_faded"))[k], segments=8)
            for z in (-0.40, -0.20, 0.0):
                self.box(side * 0.607, wall - fall - 0.020, z, (0.046, 0.034, 0.014), self.metal)

    def wing_pods(self):
        """Canted avionics pods that close the corners between the dash, the side walls and the hood."""
        deck = self.deck
        for side in (-1, 1):
            inner, outer = Vector((0.352, 0, 0.512)), Vector((0.474, 0, 0.398))
            plan = [(inner.x, inner.z), (outer.x, outer.z), (0.615, outer.z), (0.615, 0.65), (inner.x, 0.65)]
            self.b.raw_loft([[self.P(side * x, self.floor - 0.01, z) for x, z in plan],
                             [self.P(side * x, self.hood_top(x, min(z, 0.61)) - 0.016, z) for x, z in plan]], self.frame)
            along = (outer - inner).normalized()
            middle = (inner + outer) / 2
            x_axis = Vector((along.x, 0, along.z * side))
            y_axis = Vector((0, 1, 0))
            y0, y1 = deck + 0.004, self.hood_top(middle.x, 0.40) - (0.028 if self.low else 0.038)
            face = self.face(side * middle.x, (y0 + y1) / 2, middle.z, self.k._basis(x_axis, y_axis, x_axis.cross(y_axis)))
            wide, tall = (outer - inner).length - 0.010, y1 - y0
            pod = self.equipment(face, 0, 0, wide, tall, fasteners=not self.cabin)
            if self.cabin:
                self.display(pod, 0, 0, 0.082, "map" if side > 0 else "text", height=0.046)
                continue
            lamps = ((None, self.amber, None, self.glow), (self.amber, None, self.glow, self.alert))[side > 0]
            if self.low:                                                                             # one row of lamps
                for i in range(4):
                    self.push(pod, (i - 1.5) * 0.030, 0, 0.023, 0.0120, lamps[i])
                continue
            self.grille(pod, -side * 0.034, -0.004, 5, 5, 0.0066)
            for i in range(4):                                                                       # status bars
                self.push(pod, side * 0.034, tall / 2 - 0.024 - i * 0.0155, 0.030, 0.0085, lamps[i])
            self.print(pod, side * 0.034, tall / 2 - 0.0100, ("\u96fb\u6e90" if side < 0 else "\u51b7\u5374"), 0.0066)

    def rail_panels(self, side, panels):
        """Equipment plates along a console, back to front: [(z0, z1, title, fill)]."""
        top = self.face(side * 0.352, self.deck, 0, self.k.FACE_UP)
        for z0, z1, title, fill in panels:
            own = self.equipment(top, 0, (z0 + z1) / 2, RAIL, z1 - z0, title)
            if fill is not None:
                fill(own, z1 - z0)

    def hazard(self, f, h):
        """A blank plate with a danger notice."""
        self.slab(f, 0, 0, 0.128, h - 0.030, 0.006, self.metal, 0.004, (0.012, 0.012, 0.012, 0.012))
        up = f.raised(0.006)
        self.stripes(up, 0, h / 2 - 0.0285, 0.052, 0.0050)
        self.stripes(up, 0, -h / 2 + 0.0285, 0.052, 0.0050)
        self.print(up, -0.030, 0, "\u5371\u967a", 0.0105, "hazard")
        self.print(up, 0.026, 0.0052, "HIGH VOLTAGE", 0.0046)
        self.print(up, 0.026, -0.0052, "DO NOT OPEN", 0.0046)

    def stick(self, f, h=0.0):
        """Side stick: gaiter, shaft and a shaped grip with a trigger, a hat and a release button."""
        b = self.b
        for i, (r0, r1, y) in enumerate(((0.044, 0.038, 0.0), (0.040, 0.030, 0.010), (0.031, 0.020, 0.020))):
            b.cylinder(f.at(0, 0, y), f.at(0, 0, y + 0.011), r0, self.rubber, segments=14, end_radius=r1)
        b.cylinder(f.at(0, 0, 0.028), f.at(0, -0.004, 0.052), 0.0095, self.steel, segments=10)
        b.cylinder(f.at(0, -0.003, 0.048), f.at(0, -0.006, 0.060), 0.024, self.rubber, segments=14)      # hand rest
        b.cylinder(f.at(0, -0.005, 0.058), f.at(0, -0.010, 0.128), 0.0152, self.rubber, segments=12, end_radius=0.0172)
        head = self.k._basis((1, 0, 0), (0, math.sin(0.25), math.cos(0.25)), (0, -math.cos(0.25), math.sin(0.25)))
        b.box(f.at(0, -0.006, 0.142), (0.040, 0.046, 0.032), self.plate, rotation=head)
        b.box(f.at(0, 0.014, 0.116), (0.009, 0.010, 0.024), self.C("warhead"))                          # trigger
        top = self.k._Face(b, f.at(0, -0.006, 0.142), head, surface=-0.016)
        top.cylinder(-0.008, 0.008, 0.0085, 0.0062, self.metal, segments=8, end_radius=0.0078)           # hat
        self.push(top, 0.0095, 0.010, 0.008, 0.008, self.alert)
        self.push(top, 0.0095, -0.008, 0.008, 0.008)

    def left_console(self):
        def power(f, h):
            for x in (-0.026, 0.026):                                                             # power lever slots
                f.box(x, -0.006, (0.011, h - 0.040, 0.0022), self.rubber)
            for i, x in enumerate((-0.026, 0.026)):
                y = -0.012 + i * 0.022
                self.b.cylinder(f.at(x, y, 0.0), f.at(x, y + 0.010, 0.062), 0.0038, self.steel, segments=8)
                grip = f.at(x, y + 0.011, 0.068)
                self.b.box(grip, (0.026, 0.018, 0.020), (self.rubber, self.C("warhead"))[i])
            for i, text in enumerate(("FLY", "IDLE", "OFF")):
                self.print(f, 0, 0.034 - i * 0.034, text, LABEL)

        def fuel(f, h):
            for i, text in enumerate(("FWD", "AFT", "XFER")):
                self.toggle(f, -0.052 + i * 0.030, -0.007, text, lamp=self.glow)
            self.knob(f, 0.054, -0.005, 0.0115, "FEED")

        def radio(f, h):
            self.window(f, -0.022, h / 2 - 0.027, 0.094, "118.275 A")
            self.keypad(f, -0.030, -0.016, 4, 3)
            self.knob(f, 0.054, h / 2 - 0.029, 0.0085)
            self.knob(f, 0.054, -0.018, 0.0115, "VOL")

        def electric(f, h):
            for row in range(2):
                for i in range(5):
                    self.toggle(f, -0.056 + i * 0.028, 0.016 - row * 0.044,
                                (("BATT", "GEN 1", "GEN 2", "RECT", "EXT"), ("NAV", "COLL", "FORM", "PITOT", "HTR"))[row][i])

        def breakers(f, h):
            for row in range(3):
                for i in range(6):
                    x, y = -0.0575 + i * 0.023, 0.018 - row * 0.022
                    f.cylinder(x, y, 0.0030, 0.0062, self.steel, segments=8)
                    f.cylinder(x, y, 0.0085, 0.0040, self.rubber, segments=8, cap=self.C("missile"))

        hazard = self.hazard
        self.rail_panels(-1, [(-0.78, -0.655, "CIRCUIT BREAKERS", breakers), (-0.655, -0.530, "ELECTRICAL", electric),
                              (-0.530, -0.445, None, hazard), (-0.445, -0.335, "RADIO", radio), (-0.335, -0.265, "FUEL", fuel),
                              (-0.265, -0.140, None, None), (-0.140, 0.000, "POWER", power), (0.000, 0.110, "RADIO 2", radio),
                              (0.110, 0.185, "FUEL XFER", fuel), (0.185, 0.310, "ELECTRICAL", electric),
                              (0.310, 0.405, None, hazard)])
        # Collective: a tube from beside the seat with a switch box on its end.
        b, P, d = self.b, self.P, self.deck + 0.315
        b.cylinder(P(-0.205, -0.42, -0.40), P(-0.205, -0.305 + d, 0.02), 0.0125, self.metal, segments=10)
        b.cylinder(P(-0.205, -0.318 + d, -0.03), P(-0.205, -0.296 + d, 0.052), 0.0175, self.rubber, segments=12)
        b.box(P(-0.205, -0.286 + d, 0.080), (0.046, 0.036, 0.058), self.plate, rotation=rot_x(-14))
        head = self.k._Face(b, P(-0.205, -0.266 + d, 0.080), rot_x(-14) @ self.k.FACE_UP)
        self.push(head, -0.011, 0.012, 0.009, 0.009, self.alert)
        self.push(head, 0.011, 0.012, 0.009, 0.009)
        self.knob(head, 0, -0.012, 0.0062, skirt=False)

    def right_console(self):
        def cargo(f, h):
            """Sling load: hook readout, winch keys and a guarded release."""
            self.print(f, 0, h / 2 - 0.0078, "CARGO HOOK")
            self.window(f, -0.026, h / 2 - 0.029, 0.084, "0 420 KG")
            self.toggle(f, 0.050, 0.000, "REL", guard=True, lamp=self.alert)
            for i, text in enumerate(("UP", "DN", "STOP")):
                self.push(f, -0.054 + i * 0.030, -0.022, 0.024, 0.0165, self.amber if i == 2 else None, text)

        def arm(f, h):
            for i, text in enumerate(("LASER", "JETT", "FLARE")):
                self.toggle(f, -0.048 + i * 0.048, -0.010, text, guard=True, lamp=self.alert)

        def nav(f, h):
            self.window(f, 0, h / 2 - 0.027, 0.132, "N42 17.6  W071")
            self.keypad(f, -0.026, -0.016, 5, 3)
            for i in range(3):
                self.push(f, 0.048, 0.001 - i * 0.0165, 0.022, 0.0105, self.amber if i == 1 else None)

        def lights(f, h):
            for i, text in enumerate(("PNL", "CNSL", "FLOOD", "NVG")):
                self.knob(f, -0.054 + i * 0.036, -0.006, 0.0095, text)

        def systems(f, h):
            for row in range(2):
                for i in range(4):
                    self.push(f, -0.036 + i * 0.034, 0.010 - row * 0.024, 0.025, 0.0155,
                              ((None, self.amber, None, None), (None, None, self.glow, None))[row][i],
                              (("HYD", "OIL", "GEN", "XMSN"), ("ICE", "ECS", "SAS", "TEST"))[row][i])

        self.rail_panels(1, [(-0.78, -0.640, None, None), (-0.640, -0.530, "NAV", nav), (-0.530, -0.440, "SYSTEMS", systems),
                             (-0.440, -0.370, "LIGHTS", lights), (-0.370, -0.270, None, None), (-0.270, -0.185, "ARMAMENT", arm),
                             (-0.185, -0.060, None, cargo) if self.cabin else (-0.185, -0.060, "", self.stick), (-0.060, 0.010, "LIGHTS", lights), (0.010, 0.120, "NAV", nav),
                             (0.120, 0.210, "SYSTEMS", systems), (0.210, 0.295, "ARMAMENT", arm), (0.295, 0.405, None, self.hazard)])

    def pedestal(self):
        """Between the knees: a square box up to the panel with a small display and a keypad."""
        top = self.deck - 0.118                # low and near enough that the panel's bottom row shows over it
        tilt = rot_x(-24) @ self.k.FACE_UP
        for z, rise in ((0.315, -0.030), (0.350, -0.014), (0.385, 0.002)):
            self.box(0, (top + rise - 0.465) / 2, z, (0.146, top + rise + 0.465, 0.037), self.frame)
        face = self.face(0, top, 0.330, tilt)
        face.box(0, 0, (0.158, 0.165, 0.016), self.frame, lift=-0.012)
        own = self.equipment(face.raised(0.003), 0, 0, 0.154, 0.160, fasteners=False)
        if self.cabin:
            self.stick(own)
            return
        self.display(own, 0, 0.022, 0.086, "text", height=0.056)
        for i in range(5):
            self.push(own, -0.048 + i * 0.024, -0.050, 0.0175, 0.0125, self.amber if i == 3 else None)
        self.print(own, 0, -0.0670, "SYSTEMS", LABEL)

    def footwell(self):
        b = self.b
        P = lambda x, y, z: self.P(x, y + self.drop, z)  # noqa: E731  (the light deck sits lower)
        for side in (-1, 1):
            for i in range(5):                                                                     # heel mat
                self.box(side * 0.158, self.floor + 0.0045, 0.10 + i * 0.030, (0.130, 0.005, 0.021), self.rubber)
            b.box(P(side * 0.158, -0.352, 0.500), (0.092, 0.012, 0.120), self.metal, rotation=rot_x(-62))   # pedal
            for i in range(4):
                offset = rot_x(-62) @ Vector((0, 0.007, -0.042 + i * 0.028))
                b.box(tuple(Vector(P(side * 0.158, -0.352, 0.500)) + offset), (0.086, 0.005, 0.010), self.rubber, rotation=rot_x(-62))
            b.cylinder(P(side * 0.158, -0.460, 0.545), P(side * 0.158, -0.365, 0.510), 0.011, self.steel, segments=8)
            # Looms from the back of the panel down to the floor.
            for i in range(3):
                x = side * (0.092 + i * 0.013)
                b.tube([P(x, -0.385, 0.520), P(x + side * 0.004, -0.420, 0.500), P(x + side * 0.010, -0.440, 0.540),
                        P(x + side * 0.010, -0.458, 0.580)], 0.0048, (self.rubber, self.metal, self.rubber)[i], segments=6)
        self.box(0, -0.400 + self.drop, 0.600, (0.70, 0.130, 0.010), self.frame)                                # footwell bulkhead


def canopy_frame(b, eye, low):
    """Details on the canopy frame (parts._military_cockpit draws the bars): a rubber seal along the inside and
    fastener rows, so the bars read as a built-up frame."""
    from . import parts
    C = parts.C
    P = lambda x, y, z: Vector((eye[0] + x, eye[1] + y, eye[2] + z))  # noqa: E731
    foot = wall_top(low)
    for side in (-1, 1):
        runs = [] if low else [(P(side * 0.505, foot + 0.02, 0.43), P(side * 0.335, 0.29, 0.08)),
                               (P(side * 0.335, 0.29, 0.08), P(side * 0.34, 0.29, -0.35))]
        runs.append((P(side * 0.52, foot - 0.01, -0.35), P(side * 0.34, 0.29, -0.35)))
        for a, c in runs:
            along = (c - a).normalized()
            to_eye = (Vector(eye) - (a + c) / 2)
            inward = (to_eye - along * to_eye.dot(along)).normalized()
            across = along.cross(inward)
            if across.cross(along).dot(inward) > 0:   # a face looks along its -z: turn it to the pilot
                across = -across
            face = parts._Face(b, tuple((a + c) / 2), parts._basis(across, along, across.cross(along)))
            length = (c - a).length
            face.box(0, 0, (0.012, length * 0.96, 0.0205), C("rubber"))                     # seal strip
            count = int(length / 0.055)
            for i in range(count):
                y = (i + 0.5) / count * length * 0.94 - length * 0.47
                for x in (-0.0098, 0.0098):
                    face.raised(0.0165).cylinder(x, y, 0.0024, 0.0024, C("steel"), segments=6)


def spar(b, a, c, wide, deep, swatch, eye):
    """A frame bar of six facets, its ridge to the pilot."""
    from . import parts
    a, c, eye = Vector(a), Vector(c), Vector(eye)
    along = (c - a).normalized()
    to_eye = eye - (a + c) / 2
    inward = (to_eye - along * to_eye.dot(along)).normalized()
    across = along.cross(inward)
    ring = [(-0.5, -0.5), (-0.5, 0.05), (-0.2, 0.5), (0.2, 0.5), (0.5, 0.05), (0.5, -0.5)]
    b.raw_loft([[tuple(p + across * u * wide + inward * v * deep) for u, v in ring] for p in (a, c)], swatch)
