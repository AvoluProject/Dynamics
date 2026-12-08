# Zynamic Island 1.0.0

A standalone Android / LSPosed island module based on the open-source Dynamic Island project by [sampple-korea](https://github.com/sampple-korea/dynamicisland).

> **Community fork:** Zynamic Island is independent and is not affiliated with or endorsed by the upstream developer. The upstream MIT licence and copyright notice are preserved in the source distribution.

## What changed in 1.0.0

- **Fully separate runtime identity:** application ID and Java namespace `com.avolu.zynamicisland`, matching provider authority, Xposed entry point, preference store and source paths.
- **Live System UI renderer:** LSPosed loads the module into `com.android.systemui`; the island is hosted in the actual System UI process rather than being only a Settings preview.
- **iMotion is the fresh-install default:** compact activity paging, tap-to-expand, pull-to-open, horizontal swiping between activities, swipe-up hide, spring motion and animated card hand-off.
- **Shared preview/runtime renderer:** Settings preview and the System UI window use the same `IslandView` implementation and preference keys.
- **Live cross-process settings:** preference writes notify the Zynamic ContentProvider URI; a System UI ContentObserver reloads settings and the active controller refreshes its cards and presentation.
- Existing media, notifications, calls, progress, charging, Bluetooth, torch, privacy, cast and other supported system-event cards remain available, with their existing filters and controls.
- Bahasa Indonesia, searchable settings, appearance controls, haptics, animation speed and performance options are retained.

## Install and migration

This is a **new module package**, not an in-place update to `dev.android.dynamicisland`.

1. Disable the older Dynamic Island / Zynamic 0.3.x module in LSPosed.
2. Install the new Zynamic Island APK.
3. Enable Zynamic Island for the `com.android.systemui` scope in LSPosed.
4. Restart System UI using the app's action or reboot the phone.

Old preferences are not automatically migrated because the new package has its own application data and settings store. Keep the previous APK if you may need to roll back.

## Compatibility

Built against Android SDK 36 and the pinned upstream source revision. System UI hook availability is device/firmware-specific. CI can verify source, tests and APK packaging, but the final check still needs to be performed on the target Samsung One UI build.

## Credits and licence

- Upstream project: https://github.com/sampple-korea/dynamicisland
- Development fork: https://github.com/AvoluProject/dynamicisland
- Build and release recipe: https://github.com/AvoluProject/Dynamics

The upstream MIT licence and required copyright notices remain included. The Zynamic Island identity does not imply endorsement by the original developer.

## Build

Open the Actions tab and select the **Build Zynamic Island 1.0.0** workflow on the `zynamic-1.0.0` branch. A successful run uploads:
- `ZynamicIsland-1.0.0-debug.apk` (debug-signed)
- `ZynamicIsland-1.0.0-unsigned.apk` (release variant, unsigned)
- `SHA256SUMS.txt` and the unit-test report
