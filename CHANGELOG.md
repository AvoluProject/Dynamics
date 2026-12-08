# Changelog

All notable changes to Zynamic Island are documented here.

## [1.0.0] - 2026-12-08

### Added
- Dedicated standalone package identity: `com.avolu.zynamicisland`, including Java namespace, application ID, provider authority, Xposed entry point, settings file and source resource paths.
- iMotion selected as the fresh-install default in both Settings preview and the live System UI renderer.
- Full iMotion touch path enabled by default: tap-to-expand, pull-to-open, compact activity paging, horizontal swipe navigation, swipe-up hide, spring motion and animated card hand-off.
- Explicit validation for System UI Xposed initialization, LSPosed scope, provider authority and cross-process preference notifications.

### Changed
- Settings changes are delivered through the Zynamic-owned ContentProvider URI and consumed by System UI's ContentObserver, followed by a refresh from the active IslandController.
- App version advanced to 1.0.0 / versionCode 128.
- Release documentation and migration instructions updated for a clean standalone install.

### Preserved
- Existing System UI hook groups and supported event sources for media, notifications, calls, cast, progress, charging, Bluetooth, torch and privacy.
- Motion Studio alternatives, gesture settings, performance controls, searchable Settings and Bahasa Indonesia.
- Upstream attribution and MIT licence notices.

### Migration
- Package ID differs from the older module. Disable the old module, install and enable Zynamic Island 1.0.0 for `com.android.systemui`, then restart System UI.
- Existing settings are not automatically migrated.
- Device-level verification is still required on the target Samsung firmware.
