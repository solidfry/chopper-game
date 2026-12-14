"""Layered gun shots from the sound libraries on E:/Sounds (Docs/Sounds/ESoundsManifest.md).

Per gun: variant A (real recordings lead) and B (sci-fi shots lead), 4 shots each, plus one preview that plays the
gun's present sound, A and B at its real fire rate, and the files of the listening page (page/audio). Nothing in Assets is changed.
    python Tools/Audio/gun_layers.py [output folder, default Builds/GunSounds]
Each new shot gets the loudness of the present clip, so the mix in the game stays the same.
"""
import glob, os, sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, resample_poly, sosfilt

RATE = 48000
LIB = "E:/Sounds"
ASSETS = "Assets/Chopper/Audio/SFX/Guns"

# name: (rounds a minute, present clips, length s, thump Hz, A layers, B layers); a layer is (file pattern, pitch, gain, low cut Hz)
GUNS = {
    "HeavyMG": (450, ASSETS + "/HeavyMG/*.wav", 0.55, 62,
        [("Dragunov Single Shot Punchy Near", .82, 1.0, 40), ("Assault_Rifle_Single_Shot", .9, .35, 300)],
        [("Assault_Rifle_Single_Shot", .78, 1.0, 40), ("Dragunov Single Shot Punchy Near", .9, .45, 200)]),
    "ChainGun": (150, ASSETS + "/ChainGun/*.wav", 1.1, 48,
        [("Winchester Single Shot Natural Near", .68, 1.0, 35), ("Sniper_Rifle_Single_Shot", .8, .45, 200)],
        [("Sniper_Rifle_Single_Shot", .72, 1.0, 35), ("Shotgun_Single_Shot", .7, .5, 60)]),
    "Autocannon": (240, ASSETS + "/Autocannon/*.wav", .8, 55,
        [("Dragunov Single Shot Natural Near", .7, 1.0, 35), ("Shotgun_Single_Shot", .85, .5, 80)],
        [("Shotgun_Single_Shot", .78, 1.0, 35), ("Blaster_Single_Shot", .7, .4, 250)]),
    "PulseLaser": (600, "look:PulseLaser", .4, 0,
        [("Plasma_Rifle_Single_Shot", 1.1, 1.0, 120), ("Assault_Rifle_Single_Shot", 1.2, .35, 400)],
        [("Laser_Gun_Single_Shot", 1.0, 1.0, 120), ("Blaster_Single_Shot", 1.15, .4, 300)]),
    "Railgun": (30, "look:Railgun", 1.8, 42,
        [("Dragunov Single Shot Punchy Near", .6, 1.0, 35), ("Sniper_Rifle_Single_Shot", .85, .7, 120)],
        [("Sniper_Rifle_Single_Shot", .65, 1.0, 35), ("Plasma_Rifle_Single_Shot", .5, .7, 60)]),
}


def load(path):
    rate, data = wavfile.read(path)
    data = data.astype(np.float64) / (np.iinfo(data.dtype).max if data.dtype.kind == "i" else 1.0)
    if data.ndim > 1: data = data.mean(axis=1)
    g = np.gcd(rate, RATE)
    return data if rate == RATE else resample_poly(data, RATE // g, rate // g)


def pitched(x, factor):
    return np.interp(np.arange(0, len(x) - 1, factor), np.arange(len(x)), x)


def from_onset(x):
    """Cuts the silence before the shot (2 ms kept)."""
    level = np.abs(x) > np.abs(x).max() * .12
    return x[max(0, int(np.argmax(level)) - RATE // 500):]


def fit(x, n):
    out = np.zeros(n); m = min(n, len(x)); out[:m] = x[:m]; return out


def loudness(x):
    """Level of the loudest 80 ms: what a burst is heard as."""
    w = int(.08 * RATE); p = np.convolve(x ** 2, np.ones(w) / w, "same"); return np.sqrt(p.max())


def library():
    files = {}
    for root, _, names in os.walk(LIB):
        for n in names:
            if n.lower().endswith(".wav"): files[n] = os.path.join(root, n)
    return files


def pick(files, pattern, i):
    hits = sorted(p for n, p in files.items() if pattern in n)
    if not hits: raise SystemExit("no file for " + pattern)
    return hits[i % len(hits)]


def present(spec):
    if not spec.startswith("look:"): return sorted(glob.glob(spec))
    import re
    guids = re.findall(r"guid: (\w+), type: 3", open(f"Assets/Chopper/Data/Audio/Cue_Gun_{spec[5:]}.asset").read())
    by_guid = {}
    for m in glob.glob("Assets/ThirdParty/Sci-Fi Gun Sounds/**/*.wav.meta", recursive=True) + \
             glob.glob("Assets/ThirdParty/**/Sci-Fi Gun Sounds/**/*.wav.meta", recursive=True):
        by_guid[re.search(r"guid: (\w+)", open(m).read()).group(1)] = m[:-5]
    return [by_guid[g] for g in guids if g in by_guid]


def shot(files, layers, i, length, thump, level):
    n = int(length * RATE); mix = np.zeros(n)
    for pattern, pitch, gain, cut in layers:
        x = fit(from_onset(pitched(load(pick(files, pattern, i)), pitch * (1 + .015 * ((i % 3) - 1)))), n)
        x = sosfilt(butter(2, cut, "high", fs=RATE, output="sos"), x)
        mix += gain * x / max(np.abs(x).max(), 1e-9)
    if thump:
        t = np.arange(n) / RATE
        mix += .55 * np.sin(2 * np.pi * (thump * t + thump * .03 * (1 - np.exp(-t / .03)))) * np.exp(-t / .07) * np.minimum(t / .002, 1)
    mix = np.tanh(1.6 * mix / np.abs(mix).max())
    fade = int(.35 * n); mix[-fade:] *= np.cos(np.linspace(0, np.pi / 2, fade)) ** 2
    mix *= level / loudness(mix)
    peak = np.abs(mix).max()
    return mix * min(1, .97 / peak)


def burst(shots, rpm):
    gap = int(RATE * 60 / rpm); count = max(3, min(12, int(2.2 * rpm / 60)))
    out = np.zeros(gap * count + max(map(len, shots)))
    for k in range(count): s = shots[k % len(shots)]; out[k * gap:k * gap + len(s)] += s
    return out


def save(path, x):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    wavfile.write(path, RATE, (np.clip(x, -1, 1) * 32767).astype(np.int16))


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "Builds/GunSounds"
    files = library()
    page = {}
    for name, (rpm, spec, length, thump, a, b) in GUNS.items():
        old = [load(p) for p in present(spec)]
        if not old: raise SystemExit("no present clip for " + name)
        level = float(np.mean([loudness(x) for x in old]))
        sets = [old]
        for tag, layers in (("A", a), ("B", b)):
            shots = [shot(files, layers, i, length, thump, level) for i in range(4)]
            for i, s in enumerate(shots): save(f"{out}/{name}/{name}_{tag}{i + 1}.wav", s)
            sets.append(shots)
        parts = []
        for tag, s in zip(("old", "A", "B"), sets):
            b_ = burst(s, rpm); parts += [b_, np.zeros(int(.8 * RATE))]
            page.setdefault(name, {})[tag] = (b_, s[0])
        x = np.concatenate(parts); save(f"{out}/{name}_old_A_B.wav", x * min(1, .95 / np.abs(x).max()))
        print(f"{name}: level {20 * np.log10(level):.1f} dB, new " +
              ", ".join(f"{20 * np.log10(np.mean([loudness(q) for q in s])):.1f}" for s in sets[1:]) + f" dB, preview {len(x) / RATE:.1f} s")


    # One file per version for the listening page: the same gain for all three, so the compare is fair.
    for name, tags in page.items():
        for k, kind in enumerate(("burst", "shot")):
            peak = max(np.abs(v[k]).max() for v in tags.values())
            for tag, v in tags.items(): save(f"{out}/page/audio/{name}_{tag}_{kind}.wav", v[k] * .9 / peak)


main()
