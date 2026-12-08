# Dynamic Island 0.2.0 Cinematic

An unofficial community build based on [Dynamic Island by sampple-korea](https://github.com/sampple-korea/dynamicisland).

> **Unofficial community build notice:** This project is not affiliated with, endorsed by, or maintained by the original developer. Original project credits and the MIT license are preserved.

## Direction

The 0.2.0 Cinematic update adds a real Motion Studio and user-adjustable gesture behavior while retaining the original One UI / LSPosed integration and existing activity support:

- **Motion Studio:** four real engine-wide profiles, Cinematic, Liquid, Snappy and Soft. Each changes spring frequency, damping and transition timing across the island.
- **Gesture Sensitivity:** one slider adjusts pull-to-open travel, flick velocity, horizontal paging and dismissal thresholds.
- **Live preview:** profile selection updates the existing preview immediately; System UI reads the persisted profile independently.
- **Red NEW stamps:** both newly introduced settings are visibly marked in Settings.
- Refined liquid-bridge recoil, card staggering, squash/stretch and content reveal timing.
- Existing media, calls, timers, notifications, progress and system-event cards remain supported.

## Source and credits

- Original project: https://github.com/sampple-korea/dynamicisland
- Development fork: https://github.com/AvoluProject/dynamicisland
- This build: https://github.com/AvoluProject/Dynamics

The upstream source and its copyright/license notices must remain intact. See [LICENSE](LICENSE).

## Build

The GitHub Actions workflow builds the Android app from the pinned upstream source and uploads the APK as a workflow artifact. The APK is unsigned unless a signing setup is explicitly added by the repository owner.

## Build it

Open the **Actions** tab and select **Build Dynamic Island 0.2.0 Cinematic**. Each successful run uploads:

- `DynamicIsland-0.2.0-Cinematic-debug.apk` (debug-signed, intended for first install)
- `DynamicIsland-0.2.0-Cinematic-unsigned.apk` (release build, requires signing before installation)
- `SHA256SUMS.txt` and the unit-test report

The source checkout is pinned to a specific commit and patched by `scripts/apply_unofficial.py`, so builds are reproducible. The app keeps the original package ID for its SystemUI/LSPosed integration.
