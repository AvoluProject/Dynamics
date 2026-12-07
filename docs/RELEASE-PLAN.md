 # Dynamic Island 0.1.18 Unofficial

## Project identity

This is an unofficial community build based on [sampple-korea/Dynamic Island](https://github.com/sampple-korea/dynamicisland). It is not affiliated with or endorsed by the original developer. Upstream copyright, attribution and MIT license notices remain intact.

## Visual direction

- Faithful iOS 27-inspired pill and expanded-card presentation, adapted to Samsung One UI.
- Cinematic spring response with less abrupt state changes.
- A smoother liquid bridge during pill/card separation and merging.
- GPU frosted material by default for first-time users, with the original Classic renderer retained as an explicit option and fallback.

## Feature preservation

The upstream project already contains activity sources, multi-card presentation, media, calls, timers, progress, notifications, navigation-related cards, gestures, settings, Samsung SystemUI hooks, diagnostics and crash protection. This project preserves those systems rather than replacing them with nonfunctional mock screens.

## Build provenance

The build workflow checks out the AvoluProject/dynamicisland source at commit:

0d52b9de77a64cbd6e073d688b240efba6a50643

It applies the reproducible patchset in scripts/apply_unofficial.py, runs the upstream unit-test suite, and builds both a debug APK and an unsigned release APK. The debug APK is suitable for a first install. Its CI debug certificate is not a stable signing identity, so it cannot be assumed to update an APK signed by the original developer or a previous CI run.

## Compatibility boundary

The source baseline targets Android 15+ and Samsung One UI with LSPosed/Xposed API 93 compatibility. Android builds and emulator tests cannot verify the exact private SystemUI hook behavior on every Samsung firmware. Device testing remains necessary before treating this version as stable.
