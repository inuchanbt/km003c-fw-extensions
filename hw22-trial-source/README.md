# HW 2.2 backend for unified Screen Capture

The backend is generated from the repository's pinned HW 2.1 native updater and backup sources. It uses the existing authenticated updater, exact stock-application hash, full internal readback and protected-region checks.

Run `tools/prepare_hw22_trial.py --output artifacts/<new-stage> --dependencies <prepared-native-host-dependencies>`, then build the generated native-host and backup/bootstrap manifests with the `hw21-trial` Cargo feature. The feature selects the reused transfer implementation. The generated backend's target identity and loader hash are HW 2.2.

The generator uses preserved upstream dependency copies and the existing patch functions. Both standalone executables resolve the same local patched library. Use the generated Cargo locks and offline builds.

HW 2.2 requires a committed application length within 0x6fffe. This profile transfers the approved full extension image and commits the stock application length, matching the independently decoded images supplied with the owner's kit. The updater accepts only exact approved gate/extension pairs, checks the live HW 2.2 loader before writing, and confines writes to 0x4000 through 0x78000.

The private supplied backup contains a verified 1024-byte identity/calibration observation starting at 0x03000d80. This trial reads and compares that exact window. Further hardware evidence is needed to establish the complete calibration storage layout.

The importer validates all six original regions, their sidecars, overlapping internal reads, stock/loader hashes and recorded DFU hashes before creating a new normalized backup. It retains the original manifest and DFU report as provenance. Its qualification reflects the recorded DFU comparison. Live complete internal and loader verification is still required before flashing or starting an application. The external backup contains only the recorded prefix and provides no guarantee of restoring the meter's complete original NOR state.

The transferred counter and automatic-capture sources use the project's MIT code. Their approved components and the unified trial v1 components identify installed previous builds by exact full internal images. Trial v2 builds the HW 2.2 capture runtime from native/overlay207 with the localized Themes fix. It selects the nested list by widget callback and geometry and preserves the THEMES filename for simplified and traditional Chinese titles.

Check the trial or release ZIP using tools/check_capture_hw22_trial.py with the qualified local backups. tools/check_hw22_loader.py runs selected native loader instructions with simplified peripheral models. foxchengzi reported successful v1-to-v2 installation, Chinese/English tall Themes capture, normal capture, USB export and clearing. Both supplied tall Themes BMPs were verified at 240×296 through purple. Power interruption is not qualified by these checks.

Screen Capture v0.3.3 is promoted from the exact hardware-tested v2 ZIP with tools/package_capture_release.py. It keeps every native executable, extension component and license byte-identical, changes only the English/Chinese version banners, and replaces the test guides with the public installation guides. The historic trial filenames and the reused Cargo feature are implementation details.
