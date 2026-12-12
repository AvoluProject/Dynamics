# Zynamic Island 1.3.0

A standalone Android / LSPosed module based on the open-source Dynamic Island project by [sampple-korea](https://github.com/sampple-korea/dynamicisland).

> **Independent community fork.** Zynamic Island is not affiliated with or endorsed by the upstream developer. Upstream attribution and licence notices are retained.

## The 1.3.0 overhaul

The Settings app is rebuilt around five clear destinations:

| Destination | Responsibility |
|---|---|
| **Home** | Connection/status and version overview only. No long list of controls. |
| **Island** | Material, Liquid Glass, motion, card styling, colour and camera position. |
| **Tweaks** | Quick controls, notifications, system events, behaviour, performance and app rules. |
| **Lab** | Prototype queue for ideas that are not active features yet. |
| **Tools** | Search, diagnostics, smart rules, restart System UI and reset. |

### Real Backdrop material on island cards

- Island cards receive the real compositor capture already used by the upstream material pipeline.
- On Android 13+, the capture is passed through the original AndroidLiquidGlass / Backdrop 2.0.1 rounded-rectangle refraction and chromatic-dispersion shader.
- Lens radius, crop size and crop offset are derived from each card's bounds and captured screen region.
- Intensity and refraction sliders update the renderer preferences. They are not decorative preview-only controls.
- The existing frosted and classic material routes remain as fallbacks. The original Xposed/System UI card renderer is retained.

### Useful live controls

- Tap-to-expand can be enabled or disabled.
- Tap outside the expanded stack can collapse it.
- Swipe up to close expanded cards can be enabled or disabled.
- Existing swipe sensitivity, compact iMotion gestures, haptics, media visualizer, shade media, event icons, card headers and battery visibility remain available under their relevant categories.
- Liquid Glass and the other motion profiles remain independently configurable.

### Language consistency

English is the single app-resource baseline. The incomplete Indonesian app-locale option is no longer exposed, and the Indonesian resource directory mirrors the English baseline so mixed-language screens do not appear. This does not change the phone's Android system language.

## Compatibility and update identity

- Application ID: com.avolu.zynamicisland
- Settings provider authority: com.avolu.zynamicisland.settings
- LSPosed target: com.android.systemui
- Version: 1.3.0 (versionCode 131)
- The Backdrop lens path requires Android 13+; the existing material path remains available on older supported Android builds.

Android requires the signing certificate to match when updating an installed app. The Actions workflow imports the optional repository secret ZYNAMIC_DEBUG_KEYSTORE_B64 as the persistent debug key. Without that secret, each hosted runner may generate a temporary key and the next APK may not install over the previous one. The earlier 1.0.0/1.1.0/1.2.0 debug artifacts used hosted runner keys, so a one-time uninstall may be needed before adopting a stable key. Back up settings first.

The release APK is unsigned by the workflow and must be signed with your own stable keystore before installation.

## Install

1. Download ZynamicIsland-1.3.0-debug.apk from the successful Actions artifact.
2. Install it. If Android reports a signature mismatch, back up any settings, uninstall the previous debug build once, then install the new one.
3. Open LSPosed and enable Zynamic Island for com.android.systemui.
4. Restart System UI from Tools or reboot the phone.
5. Open the module and check the connection status on Home.

## Build

Open Actions → Build Zynamic Island 1.3.0 on branch zynamic-1.1.0.

A successful run uploads:

- ZynamicIsland-1.3.0-debug.apk
- ZynamicIsland-1.3.0-unsigned.apk
- SHA256SUMS.txt
- Unit-test report

The build recipe checks source integration, original Backdrop shader inclusion, five-tab navigation, the live gesture preference path, translations, framework-stub exclusion and Android APK assembly.

## Architecture

See docs/architecture/1.3.0-overview.md for navigation ownership, live preference propagation, the island material pipeline and fallback behaviour.

## Credits and licences

- Upstream Dynamic Island: https://github.com/sampple-korea/dynamicisland
- AndroidLiquidGlass / Backdrop 2.0.1: https://github.com/Kyant0/AndroidLiquidGlass
- Community build recipe: https://github.com/AvoluProject/Dynamics

Third-party notices and upstream licence files are included in the project.
