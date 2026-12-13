# OpenStalkerEngine (OSE)

Independent cross-platform S.T.A.L.K.E.R. engine project targeting the original trilogy, community modifications, Android and iOS. Formerly OpenXRay-Mobile.

**Development status: 0.3.0 — Unified Engine Architecture & Native Runtime Integration.** The pinned Android engine is the active native baseline. The OSE common library is attached to its real CApplication lifecycle through a local source overlay. iOS builds the common library and a Metal capability probe; full iOS runtime integration is pending. No verified APK, IPA or gameplay support is claimed.

## Getting started

```sh
git clone https://github.com/roxas458/OpenStalkerEngine.git
cd OpenStalkerEngine
git submodule update --init --recursive engines/openxrdroid16
```

On Windows with Git, Python 3 and JDK 17:

```powershell
py -3 tools/build_android.py --bootstrap
```

See [0.3.0 integration guide](docs/0.3.0-integration.md) for SDK versions, local overlay, native runtime events and host checks. Other engine trees remain pinned compatibility references, not additional linked runtimes.

See [CREDITS.md](CREDITS.md) for original authors and licensing conditions. No original game assets are distributed. Independent and unofficial; not affiliated with OpenXRay or GSC Game World.
