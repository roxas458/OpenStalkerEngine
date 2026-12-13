# OpenXRay-Mobile

Independent native S.T.A.L.K.E.R. mobile engine project targeting Android and iOS, the original trilogy and community mods.

**Development status: 0.2.0 — Native Cross-Platform Engine Integration.** Android build entry point uses the pinned experimental OpenXRdroid16 engine. iOS currently has a common library and Metal capability probe only. No verified APK, IPA or gameplay support is claimed.

## Getting started

```sh
git clone https://github.com/roxas458/OpenXRay-Mobile.git
cd OpenXRay-Mobile
git submodule update --init --recursive engines/openxrdroid16
```

On Windows with Git, Python 3 and JDK 17:

```powershell
py -3 tools/build_android.py --bootstrap
```

See [build and integration guide](docs/0.2.0-integration.md) for SDK versions, iOS configuration, tests and limitations. Other engine trees remain pinned for future compatibility work and can be fetched individually using git submodule update --init --recursive with the desired path.

See [CREDITS.md](CREDITS.md) for original authors and licensing conditions. No original game assets are distributed. Independent and unofficial; not affiliated with OpenXRay or GSC Game World.
