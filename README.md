# OpenStalkerEngine (OSE)

Independent cross-platform S.T.A.L.K.E.R. engine project targeting the original trilogy, community modifications, Android and iOS. Formerly OpenXRay-Mobile.

**Development status: 0.4.0 — Unified Graphics & Rendering Architecture.** Android uses the pinned native Vulkan engine with OSE texture size validation and allocation diagnostics. iOS includes an offscreen Metal fixture, not a complete engine renderer. No verified APK, IPA or gameplay support is claimed.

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

See [0.4.0 graphics guide](docs/0.4.0-graphics.md) and [0.3.0 integration guide](docs/0.3.0-integration.md) for SDK versions, local overlay, native runtime events and host checks. Other engine trees remain pinned compatibility references, not additional linked runtimes.

See [CREDITS.md](CREDITS.md) for original authors and licensing conditions. No original game assets are distributed. Independent and unofficial; not affiliated with OpenXRay or GSC Game World.
