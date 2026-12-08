# Zynamic Island 0.3.0

An unofficial community rebrand based on [Dynamic Island by sampple-korea](https://github.com/sampple-korea/dynamicisland).

> **Community build notice:** Zynamic Island is an independent project based on the original open-source Dynamic Island. It is not affiliated with or endorsed by the original developer. The upstream MIT licence and copyright notices are preserved.

## What's new in 0.3.0

- **New identity:** Zynamic Island name, redesigned adaptive launcher icon and updated app branding.
- **Settings redesign:** new branded home header, two-column quick-access tiles, clearer hierarchy and a redesigned visual system for cards, controls and navigation.
- **Interaction refresh:** press feedback, subtle scale transitions and haptic response on interactive settings surfaces.
- **Bahasa Indonesia:** added as a selectable per-app language. Untranslated specialist descriptions safely fall back to English.
- **In-app changelog:** release changes are shown in Settings → About, with version-specific release highlights.

## Kept from 0.2.0

- Motion Studio profiles: Cinematic, Liquid, Snappy and Soft.
- Gesture Sensitivity for pull-to-open, paging, flick and dismiss thresholds.
- Live preview, existing notification cards, calls, music, timers, progress and system event support.

## Compatibility and upgrade

The original application ID `dev.android.dynamicisland` and LSPosed/System UI integration are intentionally preserved. This allows 0.3.0 to update the existing installation instead of creating a separate module. The launcher icon is packaged in the new APK, so it changes when the updated app is installed.

Zynamic Island's settings UI and branding are community changes. Actual System UI behaviour still needs validation on the target Samsung firmware.

## Source and build

- Original project: https://github.com/sampple-korea/dynamicisland
- Development fork: https://github.com/AvoluProject/dynamicisland
- This build recipe: https://github.com/AvoluProject/Dynamics

Open the Actions tab and select **Build Zynamic Island 0.3.0**. A successful run uploads:
- `ZynamicIsland-0.3.0-debug.apk` (debug-signed)
- `ZynamicIsland-0.3.0-unsigned.apk` (release build, requires signing)
- `SHA256SUMS.txt` and the unit-test report
