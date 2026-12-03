"""Create an isolated HW 2.2 backend from the pinned HW 2.1 backend sources."""
import argparse
import importlib.util
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]


def replace(path, before, after):
    text = path.read_text(encoding="utf-8-sig")
    if before not in text:
        raise ValueError(f"Missing source anchor in {path}: {before[:60]}")
    path.write_text(text.replace(before, after), encoding="utf-8")


def prepare(output, dependencies):
    output = output.resolve()
    if not output.is_relative_to((ROOT / "artifacts").resolve()) or output.exists():
        raise ValueError("Use a new directory inside artifacts")
    source = ROOT / "hw21-trial-source"
    shutil.copytree(source / "native-host", output / "native-host")
    shutil.copytree(dependencies, output / ".deps/native-host")
    shutil.copytree(source / "tools", output / "tools")
    patch = output / "native-host/library-patch/hw23.rs"
    text = patch.read_text()
    text = text.replace('"2.1"', '"2.2"').replace(
        "17d51eeff9fb6abe1a7024a108006248e0aaebdaae52de69a3e26c000565d4bf",
        "5455caef1fce60b07c997f0713b9a26449fe0ff72f4815cee66d8a572ba4b6d9")
    start = text.index('    #[cfg(feature = "hw21-trial")]\n    {', text.index("pub fn validate_payload"))
    end = text.index("\n    Ok(kind)", start)
    text = text[:start] + '''
    if kind == Kind::Overlay {
        let supported = [
            (824, "6ed36e9de638b72d00d62de2d9d1cba23f9885fb0e632d6043d3ba1963d51997", 15884,
             "282aa6de2e5c5d6f68482efc05c5fa3d6d3ee1403c7da1aedb9678002ec9a905"),
            (800, "23fa02d947598e9eb4ff517df286ffb392e35825c17579f95faed2d6c72a5d48", 15872,
             "2fdda587bbb17e432d4a4b1e432bafcb408e27d4358f2bbba70c85033549d0c4"),
            (268, "0d8089b74a0dca4fed1e16e19bb356745943ab9efced926a2c4c1dc109a127ee", 16284,
             "cfc10d3d06e6e8a00b8c68a824225ae4a3cab2be8b37a3478963a78dd4e5b53a"),
            (800, "d83920d4d6d6c1605dbc41bfff6ccf0023d4321234ca1e70726b54c6faafff9e", 15940,
             "022ad0f8f2b296149bf5ead7bdf42c78d1f287136fa4146a715c8787f0ceafcc"),
            (800, "AUTO_GATE_HASH", 15944,
             "06de002b37d90f14f151399de9ba780b772cea145161e029e9152296553add18"),
        ];
        let accepted = supported.iter().any(|(gate_len, gate_hash, ext_len, ext_hash)| {
            data.len() == TAIL_OFFSET + ext_len
                && digest(&data[STOCK_LEN..STOCK_LEN + gate_len]) == *gate_hash
                && data[STOCK_LEN + gate_len..TAIL_OFFSET].iter().all(|b| *b == 255)
                && digest(&data[TAIL_OFFSET..]) == *ext_hash
        });
        if !accepted { return Err(invalid("Unapproved HW2.2 gate or extension")); }
    }''' + text[end:]
    start = text.index("    let length = match validate_payload(data)?")
    end = text.index("\n    Ok((length as u32", start)
    text = text[:start] + "    validate_payload(data)?;\n    let length = STOCK_LEN;" + text[end:]
    text = text.replace("gate.len() != TRIAL_GATE_LEN", "!matches!(gate.len(), 268 | 800 | 824)")
    start = text.index("        || !matches!(", text.index("pub fn trial_candidate"))
    end = text.index("\n    {", start)
    text = text[:start] + "        || !matches!(extension.len(), 15872 | 15884 | 16284 | 15940 | 15944)" + text[end:]
    text = text.replace("overlay[STOCK_LEN..STOCK_LEN + TRIAL_GATE_LEN].copy_from_slice(gate)",
                        "overlay[STOCK_LEN..STOCK_LEN + gate.len()].copy_from_slice(gate)")
    unused_begin = text.index('#[cfg(feature = "hw21-trial")]\nconst TRIAL_GATE_LEN')
    unused_end = text.index("const STOCK_HASH_PREFIX", unused_begin)
    text = text[:unused_begin] + text[unused_end:]
    # The approved automatic build is supplied separately as a pinned component.
    text = text.replace("AUTO_GATE_HASH", "e8dc29b9499331f18ec077a8c1a66ca76bdf80d5eb56c3c8a2567c734efd03b2")
    patch.write_text(text, encoding="utf-8")
    spec = importlib.util.spec_from_file_location("prepare22", output / "tools/prepare_native_host.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.patch_library(output / ".deps/native-host/km003c-rs")
    module.patch_backup(output / ".deps/native-host/backup/bootstrap")
    backup = output / ".deps/native-host/backup/bootstrap"
    with (backup / "Cargo.toml").open("a", encoding="utf-8") as stream:
        stream.write('\n[patch."https://github.com/okhsunrog/km003c-rs"]\n'
                     'km003c-lib = { path = "../../km003c-rs/km003c-lib" }\n')
    shutil.copy2(ROOT / "hw22-trial-source/backup.Cargo.lock", backup / "Cargo.lock")
    replace(backup / "src/lib.rs", '"2.1"', '"2.2"')
    replace(backup / "src/lib.rs", "calibration-03000c00.bin", "calibration-03000d80.bin")
    replace(backup / "src/lib.rs", "0x03000c00", "0x03000d80")
    shutil.copy2(ROOT / "hw22-trial-source/import.rs", backup / "src/import.rs")
    replace(backup / "src/lib.rs", "mod external;", "mod external;\npub mod import;")
    replace(backup / "src/main.rs", "enum Command {", """enum Command {
    ImportLegacy {
        #[arg(long)]
        source: PathBuf,
        #[arg(long)]
        output: PathBuf,
    },""")
    replace(backup / "src/main.rs", "    match Args::parse().command {",
            "    match Args::parse().command {\n        Command::ImportLegacy { source, output } => import::legacy(&source, &output)?,")
    device = output / ".deps/native-host/km003c-rs/km003c-lib/src/device.rs"
    replace(device, ".read_memory_block(CALIBRATION_ADDRESS, INFO_BLOCK_SIZE as u32)",
            '.read_memory_block(if info.hw_version == "2.2" { 0x03000d80 } else { CALIBRATION_ADDRESS }, INFO_BLOCK_SIZE as u32)')
    replace(output / "native-host/src/bundle.rs", "calibration-03000c00.bin", "calibration-03000d80.bin")
    replace(output / "native-host/src/device.rs", "0x03000c00", "0x03000d80")
    replace(output / "native-host/src/device.rs", "if !session.reader.dfu {",
            'if !session.reader.dfu || hw23::TARGET_HW == "2.2" {')
    replace(output / "native-host/src/device.rs", "if session.reader.dfu {None}",
            'if session.reader.dfu && hw23::TARGET_HW != "2.2" {None}')
    replace(output / "native-host/src/bundle.rs", "overlay.kpd21", "overlay.kpd22")
    replace(output / "native-host/src/bundle.rs", "rollback.kpd21", "rollback.kpd22")
    replace(output / "native-host/src/main.rs", "-hw21-trial", "-hw22-trial")
    print(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--dependencies", type=Path, required=True)
    prepare(**vars(parser.parse_args()))
