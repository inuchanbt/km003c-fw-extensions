# KM003C Screen Capture v0.3.3 for Windows

[日本語](INSTALL-CAPTURE-TRIAL.ja.md) · [简体中文](INSTALL-CAPTURE.zh-CN.md)

Supports exact qualified stock FW 2.0.7 on HW 2.1, 2.2 and 2.3. HW 2.1 and 2.2 require 4 MB ROM. Other revisions, including HW 2.5, are unsupported. A failed flash can prevent the meter from starting. Keep a separate copy of the original stock backup for your own meter and its recovery files.

## Before starting

1. Use 64-bit Windows 10 or 11. Check the ZIP with `Get-FileHash -Algorithm SHA256 "full path to ZIP"` and compare with its `.sha256` file. Extract the entire ZIP to a new folder.
2. Run `Install.cmd` for English or `Install-zh-CN.cmd` for Simplified Chinese. Native tool logs remain English. Close MTools and other installers, empty both measurement ports, and connect only the side USB to the same PC port used for your backup. Start the meter normally.
3. If capture firmware is installed, copy any BMPs you need before updating: unplug the side cable, wait for the screen to go dark, reconnect while holding only Left + Right, then release at `USB SCREENSHOTS`. Copy BMPs from the read-only drive. Reconnect without buttons to start normally.

## Installer menu

- **1 First install from stock firmware.** Start unmodified stock FW 2.0.7 normally. Enter the displayed serial to create the backup. For HW 2.1/2.2, confirm 4 MB ROM in Device information or POWER-Z Lab and enter `ROM4MB`. At the BOOT Loader prompt, unplug the side cable, wait for the screen to go dark, reconnect while holding only Exit, then release at `BOOT Loader` and press Enter. The tool qualifies the backup against read-only DFU reads. Keep another copy of the backup and session folder before entering `INSTALL`.
- **2 Install or update using an existing backup.** Select the original qualified `stock` folder containing `manifest.json`, or its immediate parent. For the older HW 2.2 kit, select the dated backup folder containing `manifest.json` and `dfu-verify.json`. The importer validates the old records, creates a normalized copy in a new session, and preserves the originals. Later runs can also use the imported `stock` folder. Follow the ROM/BOOT Loader prompts. The tool compares the complete internal image with the expected current or supported previous build. Enter `INSTALL` only when prompted. If the same build is already installed, it displays `This build is already installed. Skipping flash writes.` and restarts without writing flash.
- **3 Restore stock firmware.** Use the original backup for that meter. First copy out your BMPs, clear captures with the installed capture firmware, confirm success, and restart normally. Follow `CLEARED` and `RESTORE`. If the meter cannot start, follow the `DFU` and `EMERGENCY` prompts. This restores internal firmware; it does not recreate all original external-memory contents.
- **4 Identify connected meter.** Shows hardware and USB mode without writing.
- **5 Recover from known HW 2.1 QR remnants.** Requires the original backup containing those exact approved remnants and an exact match with the device. Enter `CLEAN-QR` when prompted; after stock starts and its functions work, use option 2.
- **6 Verify an existing backup and prepare files.** Creates private installation/recovery files in a new folder without accessing USB.

Option 2 accepts supported older HW 2.1 capture builds, HW 2.3 Unified Capture/v0.3.2, and exact approved HW 2.2 screen/counter/auto-capture/three-HW trial builds. Another HW 2.3 extension requires its previous `bundle` folder. The older HW 2.2 auto-capture build can start option 2 already at BOOT Loader; confirm the backed-up meter and PC port, enter `DFU`, then confirm ROM capacity. Updating a counter or auto-capture build installs manual capture.

## Capture and clear

Hold Left + Right for 0.5 to under 2 seconds and release for a normal 240×240 BMP. Hold for at least 2 seconds for a supported tall page. Wait for `CAPTURE SAVED`. Open `Application → Settings → Display → Themes` and capture the list; its tall BMP should include `blue` through `purple`. HW 2.2 also supports Chinese Themes titles. The HW 2.1/2.3 runtime is unchanged from v0.3.2; this release does not add Chinese Themes support to those runtimes.

For USB export, disconnect side USB until the screen goes dark, then reconnect while holding only Left + Right. Release at `USB SCREENSHOTS`; copy BMPs from the PC drive. To clear all captures, hold only OK for 2 seconds on that screen, release all buttons at `ERASE ALL CAPTURES?`, then hold only OK for another 2 seconds. Exit cancels. Only exact recognized DOOM data can instead show `ERASE DOOM DATA?`; its separate confirmation erases that game data. Unknown data is refused. Reconnect without buttons to leave export mode.

The kit contains stock-free extensions and tools. Installation and recovery data are generated locally from your own backup. Keep backups, generated firmware, calibration, serials and private logs private. On an error or unexpected screen, stop and review the message before retrying.

## Validation and credits

The native executables and extension components are byte-identical to three-HW trial v2. HW 2.1: tomoca2 reported successful v2 installation and English/Chinese menu operation; update, tall capture and recovery were also tested for the unchanged v0.3.2 runtime. HW 2.2: foxchengzi confirmed v1→v2 update, Chinese/English tall Themes capture, normal capture, USB export and clearing. Both supplied tall Themes BMPs were checked at 240×296 through `purple`. HW 2.3: the maintainer verified option 2 with the original backup, no-write same-build detection, normal restart, unchanged internal/loader/calibration bytes, and a 240×296 Themes BMP exported through USB. The latest HW 2.3 check did not perform a new flash or restore.

Thanks to [tomoca2](https://github.com/tomoca2) and foxchengzi for hardware testing and feedback. These observations do not establish compatibility with every unit or guarantee recovery after an interrupted flash.
