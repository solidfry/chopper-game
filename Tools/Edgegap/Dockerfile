# Dedicated server image for Edgegap (plan section 4). Setup → "Build Linux server" copies this file next to the
# build in Builds/LinuxServer. From that folder:
#   docker build -t airwing-server:<version> .
#   docker push <your Edgegap registry>/airwing-server:<version>
# or from the repo root: ./Tools/Edgegap/push.ps1 -Registry registry.edgegap.com/<org>/<app> -Version <version>
# In the Edgegap app version, add a port named "gameport", 7979/UDP: the server listens on its internal port
# (ARBITRIUM_PORT_GAMEPORT_INTERNAL; "-port" overrides it; default 7979). It stops itself when idle
# (ServerLifecycleSystem; "-idleStart" / "-idleEmpty" seconds, e.g. as extra "docker run" arguments).
FROM debian:bookworm-slim

RUN apt-get update \
    && apt-get install -y --no-install-recommends ca-certificates \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY . /app
RUN chmod +x /app/AirwingServer.x86_64

EXPOSE 7979/udp
# One job worker. Unity starts one per host core (8-24), but the deployment has half a core: the workers used it up
# just waking and sleeping. Measured 12 Dec, 3 players + 8 bots, --cpus 0.5: 8 ticks/s without this, 60 with it (17 % CPU).
ENTRYPOINT ["/app/AirwingServer.x86_64", "-batchmode", "-nographics", "-logFile", "-", "-job-worker-count", "1"]
