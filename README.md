# Zynamic Island 1.1.0

A standalone Android / LSPosed island module based on the open-source Dynamic Island project by [sampple-korea](https://github.com/sampple-korea/dynamicisland).

> **Community fork:** Zynamic Island is independent and is not affiliated with or endorsed by the upstream developer. The upstream MIT licence and copyright notice are preserved.

## What's new in 1.1.0

- **Floating pill navigation:** four persistent destinations for Beranda, Island, Experimental Lab and Setelan, with a selected capsule state, haptic feedback and compact icon/label layout.
- **Experimental Lab:** 30 prototype ideas grouped into Visual & Liquid Glass, Motion & Animation, Touch & Interaction, Live Activities, System Hooks, and Layout & Adaptation.
- **Safe experiment queue:** switches only save which prototypes should be tested later. They do not activate hooks or alter the live System UI renderer.
- **Retained runtime:** the 1.0.0 standalone application ID, provider, Xposed entry point, LSPosed System UI scope and iMotion renderer remain unchanged.

## Update compatibility

The application ID remains com.avolu.zynamicisland and versionCode is incremented to 129, so Android treats 1.1.0 as an upgrade candidate. Android also requires the APK signing certificate to match.

The 1.0.0 debug APK was built with a temporary hosted-runner key. Its private key is unavailable, so an installed 1.0.0 debug copy may require a one-time uninstall before moving to a persistent key.

For reliable updates after 1.1.0, configure the GitHub Actions repository secret ZYNAMIC_DEBUG_KEYSTORE_B64 with a base64-encoded Android debug keystore. The workflow imports it as the debug signing key on each build. Do not publish or commit the keystore. Without this secret, hosted runners generate temporary keys and a later APK may not install over the previous one.

The unsigned release APK still requires signing with your own stable keystore before installation.

## Install

1. If moving from 1.0.0 debug, back up any settings you need first.
2. Install the 1.1.0 debug APK (a one-time uninstall may be required if Android reports a signature mismatch).
3. Keep Zynamic Island enabled for com.android.systemui in LSPosed.
4. Future debug builds from this branch should update over the existing 1.1.0 installation while the cached key is retained.

## Build

Open Actions and select **Build Zynamic Island 1.1.0** on branch zynamic-1.1.0. A successful run uploads:
- ZynamicIsland-1.1.0-debug.apk
- ZynamicIsland-1.1.0-unsigned.apk
- SHA256SUMS.txt and the unit-test report

## Credits and licence

- Upstream project: https://github.com/sampple-korea/dynamicisland
- Development fork: https://github.com/AvoluProject/dynamicisland
- Build recipe: https://github.com/AvoluProject/Dynamics

The upstream MIT licence and required copyright notices remain included.
