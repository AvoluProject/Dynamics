# Changelog

All notable changes to Zynamic Island are documented here.

## [1.1.0] - 2026-12-08

### Added
- Floating pill navigation with Beranda, Island, Lab and Setelan destinations.
- Experimental Lab containing 30 queued prototype ideas across six categories.
- Local experiment queue, live selected-count indicator and one-tap clear action.
- Experimental Lab catalog unit test.

### Changed
- Reworked the Settings root into a persistent content surface with a floating capsule navigation bar.
- Added reserved scrolling space so the floating bar does not cover page controls.
- The selected top-level tab is restored after Activity recreation.
- Version advanced to 1.1.0 / versionCode 129 while preserving the standalone application ID and Xposed identity.
- GitHub Actions can import a stable debug signing key from the ZYNAMIC_DEBUG_KEYSTORE_B64 repository secret.

### Experimental status
- Experimental switches only add/remove prototypes from a local queue. They do not enable System UI hooks or claim that unfinished features work.

### Update signing note
- The previous 1.0.0 debug artifact used a temporary runner-generated signing key. The private key is unavailable, so an installed 1.0.0 debug APK may require a one-time reinstall to move onto the persistent 1.1.0 signing key.
- Configure ZYNAMIC_DEBUG_KEYSTORE_B64 before establishing the long-lived 1.1.0 installation. Without that secret, hosted runners use temporary keys and upgrades between builds can fail with a signature mismatch.
