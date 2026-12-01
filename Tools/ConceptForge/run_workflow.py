#!/usr/bin/env python3
"""Queue a Concept Forge API workflow and download its output images."""

from __future__ import annotations

import argparse
import json
import time
import urllib.parse
import urllib.request
import uuid
from pathlib import Path


def request_json(url: str, payload: dict | None = None) -> dict:
    data = None
    headers = {}
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    request = urllib.request.Request(url, data=data, headers=headers)
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.load(response)


def download(url: str, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(url, timeout=120) as response:
        destination.write_bytes(response.read())


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("workflow", type=Path)
    parser.add_argument("--server", default="http://127.0.0.1:8188")
    parser.add_argument("--output", type=Path, default=Path("output"))
    parser.add_argument("--timeout", type=int, default=1800)
    args = parser.parse_args()

    server = args.server.rstrip("/")
    workflow = json.loads(args.workflow.read_text(encoding="utf-8"))
    queued = request_json(
        f"{server}/prompt",
        {"prompt": workflow, "client_id": f"conceptforge-{uuid.uuid4()}"},
    )
    prompt_id = queued["prompt_id"]
    print(f"Queued {args.workflow.name}: {prompt_id}", flush=True)

    deadline = time.monotonic() + args.timeout
    history = None
    while time.monotonic() < deadline:
        response = request_json(f"{server}/history/{prompt_id}")
        if prompt_id in response:
            history = response[prompt_id]
            break
        time.sleep(2)
    if history is None:
        raise TimeoutError(f"Workflow did not finish within {args.timeout} seconds.")

    status = history.get("status", {})
    if status.get("status_str") == "error":
        raise RuntimeError(json.dumps(status, indent=2))

    saved: list[Path] = []
    for node_id, output in history.get("outputs", {}).items():
        for image in output.get("images", []):
            query = urllib.parse.urlencode(
                {
                    "filename": image["filename"],
                    "subfolder": image.get("subfolder", ""),
                    "type": image.get("type", "output"),
                }
            )
            filename = f"node{node_id}_{image['filename']}"
            destination = args.output / filename
            download(f"{server}/view?{query}", destination)
            saved.append(destination)
            print(destination, flush=True)

    if not saved:
        raise RuntimeError("Workflow completed without returning an image.")


if __name__ == "__main__":
    main()
