<!-- SPDX-License-Identifier: LGPL-3.0-or-later -->
<!-- Copyright (C) 2026 Pranay Kiran -->

# Modules for Musa CAD

The modules that MusaCAD publishes for [Musa CAD](https://musacad.org). Install them from inside the
program: **Manage > Applications > Modules > Available**.

> **This needs a Musa CAD newer than 0.12.0.** The current release, 0.12.0, has no modules. Until the
> next release, use Musa CAD [built from source](https://wiki.musacad.org/developer/building/) from
> its `main` branch.

| Module | What it adds | Source |
|---|---|---|
| Mechanical | Surface texture and weld symbols, balloons and a parts list | [module-mechanical](https://github.com/MusaCAD/module-mechanical) |

Report a fault in a module in the repository of its source.

## Modules by others

This list holds only modules that MusaCAD publishes, on purpose, so please do not open a pull
request to add one. [Writing a module](https://github.com/MusaCAD/MusaCAD/blob/main/docs/MODULES.md)
says how to make your own, which you can share as a zip.

## What is here

- `index.signed.json`: the list Musa CAD reads, signed with Ed25519.
- `index.json`: the same list, to read.
- `packages/`: the zip of each module. The list has the SHA-256 of each.
- `key.pub.pem`: the public key. Musa CAD has it built in.

`tools/publish.py --check` checks the signature and every zip. It needs Python and OpenSSL 3.

## License

The tools here are LGPL-3.0-or-later. Each module has its license in its zip.
