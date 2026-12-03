# KM003C Screen Capture v0.3.3 — HW 2.1 / 2.2 / 2.3, stock FW 2.0.7

Unified Windows x64 installer for exact qualified **stock FW 2.0.7** on **HW 2.1 / 2.2 / 2.3**. HW 2.1 and 2.2 require **4 MB ROM**. HW 2.5 and other unqualified versions remain unsupported.

## English

- Adds the HW 2.2 backend and imports validated backups from the older HW 2.2 kit. Existing HW 2.1/2.3 stock backups can also be reused with menu **2**. Choose the original `stock` folder or its immediate parent; for the older HW 2.2 kit, select the dated folder containing `manifest.json` and `dfu-verify.json`.
- Uses exact loader, identity, full internal-image and protected-region checks. Supported previous builds are recognized by complete-image matching. An already-installed matching build skips flash writes and restarts normally.
- Fixes tall Themes capture with Chinese titles on HW 2.2, including all entries from `blue` to `purple`. HW 2.1/2.3 native tools and runtime components remain unchanged from v0.3.2; this release does not add Chinese Themes support to those runtimes.
- Run **Install.cmd** for English or **Install-zh-CN.cmd** for Simplified Chinese. English, Japanese and Simplified Chinese instructions are included; native tool logs remain English.
- The native executables, extension components and licenses are byte-identical to the hardware-tested three-HW trial v2. Only version banners, guides and package metadata change. Users already on that trial can keep using the installed build.

**Hardware checks:** [tomoca2](https://github.com/tomoca2) reported HW 2.1 v2 installation and English/Chinese menu operation. The unchanged HW 2.1 v0.3.2 runtime also has earlier update/tall-capture/recovery testing. foxchengzi confirmed HW 2.2 update, English/Chinese tall Themes capture, normal capture, USB export and clearing; both supplied 240×296 Themes BMPs were checked through `purple`. On HW 2.3, the maintainer verified the original-backup path, same-build write skip, normal restart, unchanged internal/loader/calibration bytes and a 240×296 Themes BMP copied through USB. The latest HW 2.3 check did not perform another flash or restore.

**Before use:** verify the ZIP SHA-256, extract everything, keep another copy of your own original backup, close MTools/other installers, empty both measurement ports and use the same PC USB port as the backup. A failed flash can prevent boot. Export and clear captures with the installed firmware before restoring stock or downgrading. Restoration covers internal firmware and does not recreate all original external-memory contents. Stock firmware, device backups and calibration data are not included.

[English guide](https://github.com/inuchanbt/km003c-fw-extensions/blob/v0.3.3-fw2.0.7/docs/INSTALL-CAPTURE.md)

## 日本語

純正FW **2.0.7** 用の **HW 2.1／2.2／2.3共通キャプチャ導入ツール**です。HW 2.1／2.2はROM **4 MB**の確認が必要です。HW 2.5など未検証の版は未対応です。

既存バックアップはメニュー **2** から引き継げます。同じ版が入っていれば書き込みを省略します。HW 2.2の中国語Themes縦長撮影を修正し、`purple` まで全8項目を確認しました。HW 2.1／2.3の本体用部品はv0.3.2から変更していません。英語は **Install.cmd**、簡体字中国語は **Install-zh-CN.cmd**。英語・日本語・簡体字中国語の手順書を同梱しています。

本体用部品と実行ファイルは実機確認済みの3機種共通試験版v2と同一です。既にその試験版が入っている場合、本体の再更新は不要です。検証範囲は上記および手順書に記載しています。

[日本語手順書](https://github.com/inuchanbt/km003c-fw-extensions/blob/v0.3.3-fw2.0.7/docs/INSTALL-CAPTURE-TRIAL.ja.md)

## 简体中文

适用于原厂 **FW 2.0.7** 的 **HW 2.1／2.2／2.3 通用截图安装工具**。HW 2.1／2.2 必须确认 ROM 为 **4 MB**。HW 2.5 等未经验证的版本暂不支持。

通过菜单 **2** 继续使用本机原始备份，旧 HW 2.2 KIT 备份也可校验导入。相同版本会跳过刷写并正常启动。已修复 HW 2.2 中文主题长截图，确认包含 `blue` 至 `purple` 全部八项。HW 2.1／2.3 设备组件与 v0.3.2 相同，本次未新增这两版硬件的中文主题支持。

简体中文入口为 **Install-zh-CN.cmd**，英文入口为 **Install.cmd**。附英文、日文、简体中文指南，底层工具日志仍为英文。原生工具和设备组件与三硬件测试版 v2 完全相同；已使用该测试版的设备无需再次刷写。

使用前请校验 SHA-256，完整解压，将本机原始备份另存一份，关闭其他安装工具，两个测量端口留空，并使用备份时的同一电脑 USB 端口。刷写失败可能导致无法启动。恢复原厂或降级前请导出并清空截图。安装包不含原厂固件、设备备份或校准数据。

[简体中文指南](https://github.com/inuchanbt/km003c-fw-extensions/blob/v0.3.3-fw2.0.7/docs/INSTALL-CAPTURE.zh-CN.md)

## Thanks / 協力者 / 致谢

Thanks to **[tomoca2](https://github.com/tomoca2)** and **foxchengzi** for hardware testing and feedback.

The ZIP contains only tools, stock-free extensions and licenses. Each owner's installation/recovery files are generated locally from their qualified backup. Per-file hashes and build metadata are included in the package manifest. Offline checks cover ZIP integrity, all three backup/prepare routes, legacy import, same-build skip, previous-image matching, restore routing, damaged/unknown data rejection and launcher operation. Hardware operations in those offline routing checks are mocked.
