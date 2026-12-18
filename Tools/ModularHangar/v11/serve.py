"""Serve the V11 and V12 viewers and comparisons on a selected LAN interface."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from ipaddress import IPv4Address
from pathlib import Path
from sys import argv
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent.parent
PUBLIC = {"v11/index.html", "v11/corvid-review.html", "v11/hangar.js", "v11/lifter.js"}
PUBLIC.update({"v12/index.html", "v12/review.html", "v12/hangar.js"})
PUBLIC.update({"v12/finishes.jpg","v12/lifter-hardware.jpg","v12/corvid-bakes.jpg","v12/vanta.jpg"})
PUBLIC.update({"v12/cargo-join.jpg","v12/cargo-wall.jpg","v12/normal-proof.jpg"})
PUBLIC.update({"v12/wing-service.jpg", "v12/crew-systems.jpg", "v12/crew-armour.jpg",
               "v12/fleet.jpg", "v12/mixed.jpg", "v12/detail.jpg"})
PUBLIC.update(f"v12/{source}-{angle}.jpg" for source in ("kit02","v11","v12")
              for angle in ("armour","mount"))
PUBLIC.update("v8/" + name + ".css" for name in ("style", "display", "terminal", "layout"))
for model in ("scout", "gunship", "assault", "lifter"):
    PUBLIC.add(f"v11/parts/{model}.js")
    PUBLIC.add(f"v12/glass-{model}.jpg")
    PUBLIC.add(f"v12/bakes-{model}.jpg")
    for bundle in ("hangar", "wire"):
        PUBLIC.add(f"v10.4/kits/{model}/{bundle}.js")
for view in ("deck", "root", "rootprofile", "rootplan", "rootbelow",
             "freightnose", "freightglass", "freightside", "freightrail"):
    PUBLIC.update(p.relative_to(ROOT).as_posix() for p in (ROOT/"v11").glob(f"*-{view}.jpg"))


class Viewer(SimpleHTTPRequestHandler):
    def send_head(self):
        path = urlsplit(self.path).path
        if path in ("/", "/v11", "/v12"):
            self.send_response(302)
            self.send_header("Location", "/v11/" if path=="/v11" else "/v12/")
            self.end_headers()
            return
        if not self.path.startswith("/") or (path not in ("/v11/","/v12/") and path[1:] not in PUBLIC):
            self.send_error(404)
            return
        self.directory = str(ROOT)
        return super().send_head()

    def list_directory(self, path):
        self.send_error(404)

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()


if __name__ == "__main__":
    host = IPv4Address(argv[1])
    if not host.is_private or host.is_unspecified:
        raise SystemExit("Choose the private IPv4 address of the LAN adapter")
    with ThreadingHTTPServer((str(host), 8765), Viewer) as server:
        print(f"http://{host}:8765/v12/", flush=True)
        server.serve_forever()
