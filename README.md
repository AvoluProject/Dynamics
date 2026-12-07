# Dynamic Island 0.1.18 Unofficial

An unofficial community build based on [Dynamic Island by sampple-korea](https://github.com/sampple-korea/dynamicisland).

> **Unofficial build notice:** This project is not affiliated with, endorsed by, or maintained by the original developer. Original project credits and the MIT license are preserved.

## Direction

The 0.1.18 Unofficial development target focuses on an iOS 27-inspired experience while retaining the original One UI / LSPosed integration and existing activity support:

- Cinematic, spring-based pill and card transitions.
- More cohesive liquid morphing between the pill and expanded cards.
- Adaptive layouts for compact, expanded, and multiple activities.
- Existing media, calls, timers, notifications, progress and system-event cards.
- One UI compatibility, performance safeguards and regression tests.

## Source and credits

- Original project: https://github.com/sampple-korea/dynamicisland
- Development fork: https://github.com/AvoluProject/dynamicisland
- This build: https://github.com/AvoluProject/Dynamics

The upstream source and its copyright/license notices must remain intact. See [LICENSE](LICENSE).

## Build

The GitHub Actions workflow builds the Android app from the pinned upstream source and uploads the APK as a workflow artifact. The APK is unsigned unless a signing setup is explicitly added by the repository owner.

## Build it

Open the **Actions** tab and select **Build Dynamic Island 0.1.18 Unofficial**. Each successful run uploads:

- `DynamicIsland-0.1.18-Unofficial-debug.apk` (debug-signed, intended for first install)
- `DynamicIsland-0.1.18-Unofficial-unsigned.apk` (release build, requires signing before installation)
- `SHA256SUMS.txt` and the unit-test report

The source checkout is pinned to a specific commit and patched by `scripts/apply_unofficial.py`, so builds are reproducible. The app keeps the original package ID for its SystemUI/LSPosed integration.
