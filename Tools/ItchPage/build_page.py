"""Makes the text of the two itch.io pages (for copy and paste) and a local preview of each. Output: Builds/ItchPage (git-ignored).
Public page (page_text.md, preview.html): the shop window, no download. Playtest page (playtest_page_text.md,
playtest_preview.html): set to Restricted on itch.io, with the download and how to join."""
from pathlib import Path
OUT = Path(__file__).resolve().parents[2] / "Builds" / "ItchPage"
CONTACT = "jumpjumpdie@gmail.com"  # the address that the page already shows
# ("img", file) | ("p", text) | ("ul", items) | ("ol", items)
PAGE = [
 ("img", "strip_briefing.png"),
 ("p", "Our airspace has been brazenly compromised. I repeat, airspace COMPROMISED! Enemy choppers are over the city, and there is a live nuke on the ground between you and them."),
 ("p", "**Airwing: Nitro** is an online chopper combat game. Fly low between neon towers, build your own attack chopper, and take the nuke to the enemy base before they bring it to yours. Buildings break, towers fall, and the bomb flattens what is left."),
 ("img", "screenshots/01_lance_nose.jpg"),
 ("img", "strip_modes.png"),
 ("ul", ["**Capture the Nuke:** winch the bomb, arm it in your base, then fly it into theirs. First team to 2 rounds wins.",
         "**Team Deathmatch:** two teams, no friendly fire.",
         "**Free For All:** first pilot to 20 kills, 10 minutes on the clock.",
         "**Custom games:** host a match for your friends.",
         "**Training:** fly against bots, at any time."]),
 ("img", "screenshots/05_nuke.jpg"),
 ("img", "strip_build.png"),
 ("p", "16 choppers in 4 classes: Scout, Gunship, Assault and Lifter. Choose the guns, rockets, missiles, engine, rotor, armour and paint. Then choose one of 10 pilots, each with a special ability."),
 ("img", "screenshots/07_hangar.jpg"),
 ("img", "strip_playtest.png"),
 ("p", f"The game is in closed testing on Windows. Playtest dates will be posted here. Want to fly with us? Write to {CONTACT}."),
 ("img", "strip_controls.png"),
 ("img", "keyboard.png"),
 ("img", "gamepad.png"),
 ("p", "**First flight:** hold W to climb. Push the nose down to go forward. Watch for the lock warning, and use your flares when a missile comes."),
]
# The restricted page.
PLAYTEST = [
 ("img", "strip_playtest.png"),
 ("p", "**Early test build, Windows only.** Expect bugs. Please do not share this page, its password or the download."),
 ("ol", ["Download the zip file below. Use the newest one: older versions cannot join.",
         "Unzip the whole folder. Do not start the game from inside the zip.",
         "Run **AirwingNitro.exe**. If Windows shows a blue warning, select **More info**, then **Run anyway**. It shows because the game is not signed yet.",
         "New pilot? Open **Training** first. Five minutes is enough to learn to fly.",
         "Select **Play**, choose a mode, then **Find Match**. Bots fill the empty places.",
         "To play with friends, use **Custom Games**, or invite them to your party (this needs Steam to be running)."]),
 ("p", f"No match outside playtest times? Write to {CONTACT} and we will arrange a session."),
 ("img", "strip_controls.png"),
 ("img", "keyboard.png"),
 ("img", "gamepad.png"),
 ("p", "**First flight:** hold W to climb. Push the nose down to go forward. Watch for the lock warning, and use your flares when a missile comes."),
 ("img", "strip_feedback.png"),
 ("p", "Tell us in the comments: What was the most fun? What was confusing or unfair? Did anything break or stutter, and when? Your PC's graphics card helps us too."),
]
import re
bold = lambda t: re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
def make(name, page, button):
    md, html = [], []
    for kind, v in page:
        if kind == "img": md.append(f"[[ PICTURE: {v} ]]"); html.append(f'<img src="{v}">')
        elif kind == "p": md.append(v); html.append(f"<p>{bold(v)}</p>")
        else:
            md.append("\n".join((f"{n}. " if kind == "ol" else "- ") + x for n, x in enumerate(v, 1)))
            html.append(f"<{kind}>" + "".join(f"<li>{bold(x)}</li>" for x in v) + f"</{kind}>")
    (OUT / f"{name}page_text.md").write_text("\n\n".join(md) + "\n", encoding="utf-8")
    shots = "".join(f'<img src="screenshots/{p.name}">' for p in sorted((OUT / "screenshots").glob("*.jpg"))[:10])
    (OUT / f"{name}preview.html").write_text(f"""<!doctype html><meta charset=utf-8><title>Airwing: Nitro (preview)</title><style>
    @font-face{{font-family:M;src:url(../../Assets/Fonts/KodeMono/KodeMono-Regular.ttf)}}
    body{{margin:0;background:#06140b url(background.png) 50% 0 no-repeat;color:#d9f5e8;font:17px/1.6 M}}main{{width:960px;margin:0 auto}}
    .b{{width:100%;display:block}}.c{{display:grid;grid-template-columns:640px 1fr;gap:24px;padding:24px 16px}}.c img{{max-width:100%;display:block;margin:14px 0}}b{{color:#00FF94}}li{{margin:8px 0}}
    a{{display:inline-block;background:#FF4289;color:#fff;padding:10px 22px;border-radius:4px}}</style><main><img class=b src=banner.png><div class=c><div>{''.join(html)}{button}</div><div>{shots}</div></div></main>""", encoding="utf-8")
    print("ok", name or "public", len(page))

make("", PAGE, "")
make("playtest_", PLAYTEST, "<a>Download</a>")
