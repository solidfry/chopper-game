#!/usr/bin/env python3
"""Validate generated workflows against the installed ComfyUI node registry."""

from __future__ import annotations

import argparse
import json
import sys
import urllib.request
from pathlib import Path
from typing import Any


HERE = Path(__file__).resolve().parent


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def read_object_info(server: str) -> dict[str, Any]:
    with urllib.request.urlopen(f"{server.rstrip('/')}/object_info", timeout=30) as response:
        return json.load(response)


def validate_ui(path: Path, object_info: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    workflow = load_json(path)
    nodes = workflow.get("nodes", [])
    links = workflow.get("links", [])
    by_id = {node["id"]: node for node in nodes}
    link_ids = [link[0] for link in links]
    if len(by_id) != len(nodes):
        errors.append("duplicate UI node IDs")
    if len(set(link_ids)) != len(link_ids):
        errors.append("duplicate UI link IDs")
    for node in nodes:
        if node["type"] not in object_info:
            errors.append(f"node {node['id']} has unknown type {node['type']}")
    for link in links:
        link_id, origin_id, origin_slot, target_id, target_slot, link_type = link
        if origin_id not in by_id or target_id not in by_id:
            errors.append(f"link {link_id} points to a missing node")
            continue
        origin = by_id[origin_id]
        target = by_id[target_id]
        if origin_slot >= len(origin.get("outputs", [])):
            errors.append(f"link {link_id} has an invalid origin slot")
            continue
        if target_slot >= len(target.get("inputs", [])):
            errors.append(f"link {link_id} has an invalid target slot")
            continue
        output_type = origin["outputs"][origin_slot].get("type")
        input_type = target["inputs"][target_slot].get("type")
        if output_type != link_type or input_type != link_type:
            errors.append(
                f"link {link_id} type mismatch: {output_type} -> {input_type}, encoded as {link_type}"
            )
        if link_id not in origin["outputs"][origin_slot].get("links", []):
            errors.append(f"link {link_id} is missing from its origin output")
        if target["inputs"][target_slot].get("link") != link_id:
            errors.append(f"link {link_id} is missing from its target input")
    return errors


def validate_api(path: Path, object_info: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    workflow = load_json(path)
    for node_id, node in workflow.items():
        node_type = node.get("class_type")
        if node_type not in object_info:
            errors.append(f"node {node_id} has unknown type {node_type}")
            continue
        input_spec = object_info[node_type].get("input", {})
        required = input_spec.get("required", {}) if isinstance(input_spec, dict) else {}
        for input_name in required:
            if input_name not in node.get("inputs", {}):
                errors.append(f"node {node_id} ({node_type}) is missing required input {input_name}")
        for input_name, value in node.get("inputs", {}).items():
            if not (isinstance(value, list) and len(value) == 2 and isinstance(value[0], str)):
                continue
            if value[0] not in workflow:
                errors.append(
                    f"node {node_id} input {input_name} points to missing node {value[0]}"
                )
    return errors


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--server", default="http://127.0.0.1:8189")
    parser.add_argument("--workflows", type=Path, default=HERE / "workflows")
    args = parser.parse_args()

    object_info = read_object_info(args.server)
    failures = 0
    for path in sorted(args.workflows.glob("*.json")):
        errors = validate_ui(path, object_info) if path.name.endswith("_UI.json") else validate_api(path, object_info)
        if errors:
            failures += 1
            print(f"FAIL {path.name}")
            for error in errors:
                print(f"  {error}")
        else:
            print(f"PASS {path.name}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
