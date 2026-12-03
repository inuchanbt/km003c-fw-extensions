# Unified Screen Capture trial v2 for HW 2.1 / 2.2 / 2.3

Use stock FW 2.0.7 and the original backup for your meter. Verify 4 MB ROM on HW 2.1 and 2.2. Keep a separate backup copy. A failed flash can prevent the meter from starting.

Trial v2 updates the HW 2.2 Themes capture to select the nested scrollable list by widget type and geometry. The updated capture component passed offline models and needs a hardware check with the Chinese UI. To update from trial v1, select option 2 with the same backup and confirm INSTALL after the full internal image match. Capture Themes in Chinese and English, check the THEMES BMP contains blue through purple, then check normal capture and USB export. Existing captures can be kept during the update.

1. Copy out any BMPs you need. Close MTools and other installers, leave both measurement ports empty, and connect the side USB port to the same PC port used for the backup. Start normally.
2. Extract the entire ZIP to a new folder. Run Install.cmd and choose option 4 to check the hardware revision.
3. Run it again and choose option 2. Select the original stock backup or its immediate parent. For the older HW 2.2 kit, select the timestamp folder containing manifest.json and dfu-verify.json. The installer validates and imports it into a new private folder. You can also select that imported stock folder on later runs.
4. Confirm ROM4MB when asked. At the BOOT Loader prompt, unplug the side cable, wait for the screen to go dark, hold Exit only and reconnect to the same PC port. Release Exit at BOOT Loader and press Enter.
5. HW 2.1 and 2.3 running released v0.3.2 should skip flash writes and start normally. HW 2.2 should identify a supported previous build by matching the entire internal image, then ask for INSTALL. For the HW 2.2 auto-capture build, enter BOOT Loader with Exit before starting option 2. Verify the backed-up meter and PC port, type DFU, confirm ROM capacity, and continue with read-only verification.
6. Open Application → Settings → Display → Themes. Hold Left and Right together for at least 2 seconds. After CAPTURE SAVED, unplug the side cable and reconnect while holding only Left and Right. Release at USB SCREENSHOTS. Copy the THEMES BMP and check that it includes every entry from blue through purple. Check a normal capture too.
7. Repeat option 2. All three hardware revisions should now skip flash writes and start normally.

For the restore test, copy out your BMPs, clear captures using the installed firmware and confirm success, then start normally. Use option 3 with the same backup and follow the CLEARED and RESTORE prompts. Check the stock screen and measurement functions. Use option 2 to reinstall, then repeat normal capture, tall capture and USB export.

Stop on an error or unexpected display and report the message and device state. Keep device backups, calibration, serials and personal paths private. This trial installs manual capture firmware when updating from the older HW 2.2 counter or auto-capture builds.
