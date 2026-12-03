//! Import the six-region HW2.2 kit backup into a new, private native backup.
//! Recorded DFU evidence is retained as provenance. Live full-image verification
//! remains mandatory before a flash or application start.
use crate::*;
use serde_json::{Value, json};

fn parse(raw: &[u8]) -> Result<Value> {
    Ok(serde_json::from_slice(raw.strip_prefix(&[0xef, 0xbb, 0xbf]).unwrap_or(raw))?)
}

fn region(source: &Path, manifest: &Value, name: &str, address: u32, size: usize) -> Result<Vec<u8>> {
    let entries = manifest["regions"].as_array().context("Missing regions")?;
    let matches: Vec<_> = entries.iter().filter(|r| r["file"] == name).collect();
    ensure!(matches.len() == 1, "Missing or duplicate legacy region {name}");
    let entry = matches[0];
    let saved_address = entry["address"].as_i64().context("Invalid region address")?;
    ensure!(saved_address == i64::from(address) || saved_address == i64::from(address as i32),
            "Legacy region address differs: {name}");
    ensure!(entry["bytes"].as_u64() == Some(size as u64) && entry["matching_reads"] == 2,
            "Legacy region bounds or read count differs: {name}");
    let bytes = fs::read(source.join(name))?;
    ensure!(bytes.len() == size && entry["sha256"] == digest(&bytes), "Legacy region hash differs: {name}");
    let sidecar = parse(&fs::read(source.join(format!("{name}.verified.json")))?)?;
    ensure!(&sidecar == entry, "Legacy verification sidecar differs: {name}");
    let sha = fs::read_to_string(source.join(format!("{name}.sha256")))?;
    ensure!(sha.trim_start_matches('\u{feff}').split_whitespace().next() == Some(digest(&bytes).as_str()),
            "Legacy checksum sidecar differs: {name}");
    Ok(bytes)
}

pub fn legacy(source: &Path, output: &Path) -> Result<()> {
    let source = source.canonicalize()?;
    ensure!(!output.exists(), "Import output must be new");
    let parent = output.parent().context("Output needs a parent")?.canonicalize()?;
    ensure!(!parent.starts_with(&source), "Import output must be outside the original backup");
    let raw = fs::read(source.join("manifest.json"))?;
    let m = parse(&raw)?;
    ensure!(m["schema_version"] == 2 && m["mode"] == "Application"
        && m["regions"].as_array().map(Vec::len) == Some(6), "Unsupported legacy backup layout");
    let identity: Identity = serde_json::from_value(json!({
        "model":m["identity"]["model"], "hardware":m["identity"]["hardware"],
        "firmware":m["identity"]["firmware"], "firmware_date":m["identity"]["firmware_date"],
        "serial":m["identity"]["serial"]
    }))?;
    identity.supported()?;
    let port: UsbPort = serde_json::from_value(m["usb_port"].clone())?;
    ensure!(!port.bus_id.is_empty() && !port.port_chain.is_empty(), "Missing physical USB port");
    let app = region(&source, &m, APP, 0x4000, 0x6f8c0)?;
    ensure!(digest(&app) == "c63057eaf08b8625e7ac2fc7270c06d75515e78fdbdd46080bdf4b696984ec67",
            "Unknown stock application");
    let loader = region(&source, &m, LOADER, 4, 0x3ffc)?;
    ensure!(digest(&loader) == "5455caef1fce60b07c997f0713b9a26449fe0ff72f4815cee66d8a572ba4b6d9",
            "Unknown HW2.2 loader");
    let tail = region(&source, &m, "internal-tail-00070000.bin", 0x70000, 0x10000)?;
    ensure!(tail[0x38c0..0x8000].iter().all(|b| *b == 255), "Legacy backup contains an extension");
    let calibration = region(&source, &m, "calibration-03000d80.bin", 0x03000d80, 1024)?;
    let internal = region(&source, &m, "internal-0x000000-0x080000.bin", 0, 0x80000)?;
    ensure!(internal[4..0x4000] == loader && internal[0x4000..0x738c0] == app
        && internal[0x70000..] == tail, "Legacy overlapping internal reads disagree");
    let external = region(&source, &m, "external-0x000000-0x3D0900.bin", 0x98000000, 0x3d0000)?;
    let dfu_raw = fs::read(source.join("dfu-verify.json"))?;
    let dfu = parse(&dfu_raw)?;
    ensure!(dfu["mode"] == "Dfu" && dfu["all_match"] == true, "Legacy DFU verification missing");
    for (name, data) in [(APP, &app), (LOADER, &loader),
                         ("internal-tail-00070000.bin", &tail), ("calibration-03000d80.bin", &calibration)] {
        let entries = dfu["regions"].as_array().context("Missing DFU regions")?;
        let matches: Vec<_> = entries.iter().filter(|r| r["file"] == name).collect();
        ensure!(matches.len() == 1 && matches[0]["matches"] == true
            && matches[0]["sha256"] == digest(data), "Legacy DFU record differs: {name}");
    }
    fs::create_dir(output)?;
    let mut regions = Vec::new();
    for ((name, address, size), data) in stock_regions(app.len()).into_iter().zip(
        [&app[..], &loader[..], &tail[..], &calibration[..], &external[..0x300000]]) {
        ensure!(data.len() == size, "Invalid imported region length");
        regions.push(save_region(output, name, address, data)?);
    }
    save_json(&output.join("manifest.json"), &Manifest {
        schema_version: 1, identity, usb_port: port.clone(), regions,
    })?;
    verify_stock(output)?;
    let qualified = output.join("dfu-recovery-check");
    fs::create_dir(&qualified)?;
    save_region(&qualified, "loader.bin", 4, &loader)?;
    save_region(&qualified, APP, 0x4000, &app)?;
    save_json(&qualified.join("verified.json"), &Qualification {
        schema_version: 1, stock_manifest_sha256: digest(&fs::read(output.join("manifest.json"))?),
        usb_port: port, loader_matches_stock: true, application_matches_stock: true,
    })?;
    save(&output.join("legacy-manifest.json"), &raw)?;
    save(&output.join("legacy-dfu-verify.json"), &dfu_raw)?;
    save_json(&output.join("import-provenance.json"), &json!({
        "schema":1, "source_manifest_sha256":digest(&raw),
        "qualification_origin":"legacy recorded DFU hashes, checked against complete saved regions",
        "live_usb_access":false, "external_prefix_bytes":0x300000,
        "live_full_image_verification_required_before_write":true
    }))?;
    verify_qualified(output)?;
    println!("Legacy HW2.2 backup imported into a new folder. Original files preserved. No USB accessed.");
    Ok(())
}

fn save_region(dir: &Path, name: &str, address: u32, data: &[u8]) -> Result<Region> {
    let r = Region { file: name.into(), address, bytes: data.len(), sha256: digest(data), matching_reads: 2 };
    save(&dir.join(name), data)?;
    save(&dir.join(format!("{name}.sha256")), format!("{}  {name}\n", r.sha256).as_bytes())?;
    save_json(&dir.join(format!("{name}.verified.json")), &r)?;
    Ok(r)
}
