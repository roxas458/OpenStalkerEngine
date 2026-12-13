# OpenXRay-Mobile

An independent project aiming to bring the original S.T.A.L.K.E.R. trilogy and community-made modifications to Android and iOS through a unified native X-Ray platform, with mobile-optimized graphics, customizable touch controls, improved performance and mod compatibility.

**Development status:** 0.1.0 source integration foundation. No working mobile build or game compatibility is claimed yet. This repository pins upstream source trees as separate Git submodules; no upstream history is merged into the parent repository.

## Obtain the full upstream source trees

```sh
git clone --recurse-submodules https://github.com/roxas458/OpenXRay-Mobile.git
cd OpenXRay-Mobile
git submodule status --recursive
```

For an existing checkout, run `git submodule update --init --recursive`.

## Architecture direction

- Begin with the existing experimental Android ARM64/Vulkan port and validate a real build before adding more engines.
- Keep X-Ray 1.0/1.6 and Monolith compatibility boundaries separate; do not merge incompatible engine or Lua APIs indiscriminately.
- Add native iOS ARM64 support and a suitable rendering backend after a verified Android baseline.
- Implement the shared launcher, game data import, mod profiles and touch UI once engine boot is validated.

The supported titles and mods are targets, not verified compatibility. See [CREDITS.md](CREDITS.md) for attribution and licensing restrictions. Original game resources are not included.
