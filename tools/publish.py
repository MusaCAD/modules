#!/usr/bin/env python3
# SPDX-License-Identifier: LGPL-3.0-or-later
# Copyright (C) 2026 Pranay Kiran
"""Makes and signs the list of modules from the zips in packages/.

    tools/publish.py KEY.pem    writes index.json and index.signed.json
    tools/publish.py --check    checks the signature and every zip

The newest version of each module is listed. Needs OpenSSL 3. The private key never belongs in
this repository.
"""
import base64
import datetime
import hashlib
import json
import pathlib
import re
import subprocess
import sys
import tempfile
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
LARGEST_ICON = 32 * 1024  # the program shows no larger one
SIGNED = ROOT / "index.signed.json"
PLAIN = ROOT / "index.json"


def openssl(*args):
    return subprocess.run(["openssl", *map(str, args)], check=True, capture_output=True).stdout


def icon(z, folder, module):
    """The module's picture for the list: its own, or the one of its first command."""
    name = module.get("icon") or next((c["icon"] for c in module.get("commands", []) if c.get("icon")), None)
    if name is None:
        return {}
    if folder + name not in z.namelist():
        sys.exit(f"{module['id']}: {name} is not in the zip")
    svg = z.read(folder + name).decode().strip()
    if not svg.startswith("<svg") or len(svg) > LARGEST_ICON:
        sys.exit(f"{module['id']}: {name} has to start with <svg and be 32 KB at most")
    return {"icon": svg}


def entry(path):
    data = path.read_bytes()
    with zipfile.ZipFile(path) as z:
        names = [n for n in z.namelist() if re.fullmatch(r"([^/]+/)?module\.json", n)]
        if len(names) != 1:
            sys.exit(f"{path.name}: one module.json is needed")
        module = json.loads(z.read(names[0]))
        picture = icon(z, names[0].removesuffix("module.json"), module)
    if path.name != f"{module['id']}-{module['version']}.zip":
        sys.exit(f"{path.name}: the module calls itself {module['id']}-{module['version']}")
    return {"file": f"packages/{path.name}", "size": len(data), "sha256": hashlib.sha256(data).hexdigest(), **picture, "module": module}


def listed():
    newest = {}
    for path in sorted((ROOT / "packages").glob("*.zip")):
        e = entry(path)
        version = [int(n) for n in re.findall(r"\d+", e["module"]["version"])]
        if e["module"]["id"] not in newest or version > newest[e["module"]["id"]][0]:
            newest[e["module"]["id"]] = (version, e)
    return [e for _, (_, e) in sorted(newest.items())]


def check():
    outer = json.loads(SIGNED.read_text())
    text = base64.b64decode(outer["list"], validate=True)
    with tempfile.TemporaryDirectory() as d:
        t, s = pathlib.Path(d, "text"), pathlib.Path(d, "signature")
        t.write_bytes(text)
        s.write_bytes(base64.b64decode(outer["signature"], validate=True))
        openssl("pkeyutl", "-verify", "-pubin", "-inkey", ROOT / "key.pub.pem", "-rawin", "-in", t, "-sigfile", s)
    if text != PLAIN.read_bytes():
        sys.exit("index.json is not what was signed")
    if json.loads(text)["modules"] != listed():
        sys.exit("the list does not match packages/")
    print("good: list", json.loads(text)["serial"])


def publish(key):
    before = json.loads(PLAIN.read_text())["serial"] if PLAIN.exists() else 0
    index = {
        "kind": "musacad-modules",
        "format": 1,
        "serial": before + 1,
        "date": datetime.date.today().isoformat(),
        "modules": listed(),
    }
    text = (json.dumps(index, indent=2, ensure_ascii=False) + "\n").encode()
    with tempfile.TemporaryDirectory() as d:
        t = pathlib.Path(d, "text")
        t.write_bytes(text)
        signature = openssl("pkeyutl", "-sign", "-inkey", key, "-rawin", "-in", t)
    PLAIN.write_bytes(text)
    SIGNED.write_text(json.dumps({"list": base64.b64encode(text).decode(), "signature": base64.b64encode(signature).decode()}) + "\n")
    check()


if len(sys.argv) != 2:
    sys.exit(__doc__)
check() if sys.argv[1] == "--check" else publish(sys.argv[1])
