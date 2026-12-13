# OpenStalkerEngine (OSE)

Independent cross-platform S.T.A.L.K.E.R. engine project targeting the original trilogy, community modifications, Android, iOS and future desktop platforms. Formerly OpenXRay-Mobile.

**Development status: 0.9.0 — Full Engine Integration & Experimental Build Preparation.** Android has a separate OSE app identity; desktop applies two shared gameplay fixes to OpenXRay. Both manual builds remain unverified; donor trees are not merged.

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

See [0.9.0 experimental build guide](docs/0.9.0-experimental.md), [0.8.0 stability guide](docs/0.8.0-stability.md), [0.7.0 consolidation guide](docs/0.7.0-consolidation.md), [0.6.0 gameplay guide](docs/0.6.0-gameplay.md), [0.5.0 resource guide](docs/0.5.0-resources.md), [0.4.0 graphics guide](docs/0.4.0-graphics.md) and [0.3.0 integration guide](docs/0.3.0-integration.md) for SDK versions, local overlay, native runtime events and host checks. Other engine trees remain pinned compatibility references, not additional linked runtimes.

See [CREDITS.md](CREDITS.md) for original authors and licensing conditions. No original game assets are distributed. Independent and unofficial; not affiliated with OpenXRay or GSC Game World.
