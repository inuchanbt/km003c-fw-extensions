# Compatibility and versioning

[日本語](COMPATIBILITY.ja.md)

| Stock firmware | Hardware | QR | Screen capture |
| --- | --- | --- | --- |
| 2.0.7, exact qualified hashes | 2.1 (4 MB ROM) | Unsupported in the current release | v0.3.3 installer tested; unchanged v0.3.2 runtime previously tested for update, tall capture and recovery |
| 2.0.7, exact qualified hashes | 2.2 (4 MB ROM) | Unsupported in the current release | v0.3.3 components tested as three-HW trial v2; update, Chinese/English tall Themes, USB export and clearing confirmed |
| 2.0.7, exact profile hashes | 2.3 | Hardware tested on one meter | v0.3.3 same-build skip/restart and tall Themes USB export tested; runtime unchanged from v0.3.2 |
| Any other version/build or hardware | Any | Unsupported | Unsupported |

The application and loader hashes for HW 2.3 are in [the profile](../firmware/v2.0.7/profile.json). The HW 2.1 backend carries its own loader check in [the library patch](../hw21-trial-source/native-host/library-patch/hw23.rs). Device identity and backup checks run locally in the updater.

HW 2.2 uses the pinned loader hash and the recorded 1024-byte identity/calibration window at `0x03000d80` in [its source preparer](../tools/prepare_hw22_trial.py). This does not establish the complete calibration storage layout. Backups remain private. HW 2.5 is unsupported pending hardware qualification.

The general-purpose kit uses SemVer from `VERSION`. The unified capture installer specifies v0.3.3 in [its release packager](../tools/package_capture_release.py), promoting the exact tested three-HW trial v2. Tags such as `v0.3.3-fw2.0.7` identify the release and stock firmware target. Reference extension hashes identify compiler-specific builds.

For a new stock version, add a profile directory and a dedicated implementation/build route. Requalify loader/application hashes, RAM ownership, GUI/input/display APIs, USB ABI, flash erase/program bounds and recovery. Preserve existing profiles and fail closed on unknown versions. `tools/build_firmware.py` explicitly routes supported implementations; a profile JSON alone does not enable a new version.

No private stock application, loader, update package, identity, calibration or capture belongs in commits, CI artifacts or releases. Windows kits contain only tools and stock-free extension components; they derive private installation/recovery files from each owner's qualified backup. See [installation](INSTALL.md).
