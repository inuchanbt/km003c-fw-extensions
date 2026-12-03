"""Check the three-HW trial offline. USB and flash calls are replaced only in a temporary copy."""
import argparse
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from check_capture_trial import (MOCK, NATIVE_ENTRY, SCRIPT, MANIFEST, inventory, run,
                                powershell, inspect, state, write_manifest, CMD)
from package_capture_trial import digest
from package_capture_hw22_trial import RELEASE_SHA


def check(archive, release, stock21, stock22, stock23, legacy_firmware, previous_trial):
    stocks = [stock21, stock22, stock23]
    before = [inventory(p) for p in stocks]
    assert digest(release.read_bytes()) == RELEASE_SHA
    assert archive.with_suffix(".zip.sha256").read_text().split() == [digest(archive.read_bytes()), archive.name]
    with TemporaryDirectory(prefix="KM003C three HW ") as tmp:
        root = Path(tmp)
        kit = root / "Windows kit 日本語"
        with ZipFile(archive) as z, ZipFile(release) as old:
            assert z.testzip() is None
            manifest = json.loads(z.read(MANIFEST))
            assert manifest["stock_free"]
            if manifest["distribution"] == "release":
                from package_capture_release import TRIAL_SHA, VERSION
                assert manifest["version"] == VERSION
                assert manifest["tested_trial_sha256"] == TRIAL_SHA
                assert manifest["hardware"] == ["2.1", "2.2", "2.3"]
            else:
                assert manifest["distribution"] == "private trial"
            expected = {r["path"] for r in manifest["files"]}
            assert set(z.namelist()) == expected | {MANIFEST}
            assert len(z.namelist()) == len(expected) + 1
            for r in manifest["files"]:
                data = z.read(r["path"])
                assert (len(data), digest(data)) == (r["bytes"], r["sha256"])
            for name in old.namelist():
                if name.startswith(("hw21/", "hw23/")):
                    assert z.read(name) == old.read(name)
            assert z.read(SCRIPT).decode("utf-8-sig").isascii()
            assert all(not n.lower().endswith((".mencrypt", ".kpd21", ".kpd22", ".bmp", ".elf"))
                       for n in expected)
            z.extractall(kit)
        run([CMD, "/d", "/c", "Install.cmd", "-CheckPackage"], cwd=kit)
        assert b"HW 2.1 / 2.2 / 2.3" in powershell(kit, [], keyboard="0\n")
        outputs = root / "private"
        outputs.mkdir()
        for stock in stocks:
            powershell(kit, ["-Action", "Prepare", "-BackupPath", stock, "-DataDirectory", outputs])
        imported = next(outputs.glob("hw2.2-*/stock"))
        prepare22 = next(outputs.glob("hw2.2-*/prepared/expected-overlay-internal.bin"))
        assert prepare22.is_file()
        backend = kit / "hw22/km003c-overlay-host.exe"
        run([kit / "hw22/km003c-backup.exe", "verify", "--stock", imported, "--require-dfu"], cwd=kit)
        # Derive the installed states with the actual native backend.
        old_hashes = {}
        for version in ("screen-0.3.1", "counter", "autocap"):
            out = outputs / version
            run([backend, "--stock", imported, "package-trial", "--overlay",
                 kit / "hw22/legacy" / version, "--output", out], cwd=kit)
            expected = (out / "expected-overlay-internal.bin").read_bytes()
            old_hashes[version] = digest(expected)
            # Independent container decode verifies the legacy committed size/CRC
            # against the originally supplied images, including their alignment.
            verify_legacy(legacy_firmware / {
                "screen-0.3.1": "KM003C_2.2_screen.mencrypt",
                "counter": "KM003C_2.2_screen_count.mencrypt",
                "autocap": "KM003C_2.2_autocap.mencrypt",
            }[version], expected)
        with ZipFile(previous_trial) as previous:
            assert digest(previous_trial.read_bytes()) == "556b6ba150ab701c7bda1c0d2dcb9ab1bab48d137907e954b07d21720cdb18da"
            previous.extractall(root / "previous-trial")
        old_kit = root / "previous-trial/hw22"
        prior_output = outputs / "prior-unified"
        run([old_kit / "km003c-overlay-host.exe", "--stock", imported, "package-trial",
             "--overlay", old_kit / "overlay", "--output", prior_output], cwd=kit)
        out = outputs / "unified-v1"
        run([backend, "--stock", imported, "package-trial", "--overlay",
             kit / "hw22/legacy/unified-v1", "--output", out], cwd=kit)
        assert (out / "expected-overlay-internal.bin").read_bytes() == (
            prior_output / "expected-overlay-internal.bin").read_bytes()
        old_hashes["unified-v1"] = digest((out / "expected-overlay-internal.bin").read_bytes())
        corrupted = root / "bad components"
        shutil.copytree(kit / "hw22/overlay", corrupted)
        data = (corrupted / "extension.bin").read_bytes()
        (corrupted / "extension.bin").write_bytes(data[:-1] + bytes([data[-1] ^ 1]))
        run([backend, "--stock", imported, "package-trial", "--overlay", corrupted,
             "--output", outputs / "rejected"], cwd=kit, expected=1)
        print("PASS real backup import, prepare/audit for 3 HWs, exact legacy states and damaged component rejection", flush=True)

        # Alter only the disposable script. The real executables still handle
        # import, prepare and audit. Every live command must match this mock.
        script = kit / SCRIPT
        source = script.read_text(encoding="utf-8-sig")
        assert source.count(NATIVE_ENTRY) == 1
        mock = MOCK.replace("'verify', 'prepare', 'package-trial', 'audit'",
                            "'verify', 'prepare', 'package-trial', 'audit', 'import-legacy'")
        script.write_text(source.replace(NATIVE_ENTRY, NATIVE_ENTRY + mock), encoding="utf-8-sig")
        write_manifest(kit)
        scenario = root / "scenario.json"
        log = root / "calls.txt"
        def simulate(stock, keyboard, checks, expected=0, inspects=None, fail=0):
            log.unlink(missing_ok=True)
            scenario.write_text(json.dumps({
                "stock": str(stock),
                "inspects": inspects or [inspect(stock), inspect(stock, mode="Dfu")],
                "checks": checks, "write_exit": fail, "fail_launch": "",
            }), encoding="ascii")
            text = powershell(kit, ["-DataDirectory", root / "mock results"], keyboard=keyboard,
                              expected=expected, CAPTURE_MOCK_SCENARIO=str(scenario),
                              CAPTURE_MOCK_LOG=str(log))
            mutations = {"stock", "flash-probe", "restore", "cleanup-known-qr", "start-probe", "start-stock"}
            calls = [line.split(",", 2) for line in log.read_text(encoding="utf-8-sig").splitlines()]
            return [c for c in calls if c[1] in mutations], text

        for stock, hardware in ((stock21, "hw21"), (stock23, "hw23"), (imported, "hw22")):
            rom = "ROM4MB\n" if hardware != "hw23" else ""
            keys = f"2\n\n{stock}\n{rom}\n"
            calls, text = simulate(stock, keys, [state("overlay-probe")])
            assert [c[:2] for c in calls] == [[hardware, "start-probe"]]
            assert b"Skipping flash writes" in text
            print("PASS same-version skip " + hardware, flush=True)
        keys22 = f"2\n\n{imported}\nROM4MB\n\n"
        for version, sha in old_hashes.items():
            calls, _ = simulate(imported, keys22 + "INSTALL\n", [state("unknown-within-write-span", sha)])
            assert [c[:2] for c in calls] == [["hw22", "flash-probe"], ["hw22", "start-probe"]]
            assert Path(calls[0][2]).name == version
            print("PASS menu2 previous build " + version, flush=True)
        calls, _ = simulate(imported, keys22 + "INSTALL\n", [state("original-stock")])
        assert [c[1] for c in calls] == ["flash-probe", "start-probe"]
        calls, _ = simulate(imported, f"2\n\n{imported}\nDFU\nROM4MB\nINSTALL\n",
                            [state("unknown-within-write-span", old_hashes["autocap"])],
                            inspects=[inspect(imported, mode="Dfu")])
        assert [c[1] for c in calls] == ["flash-probe", "start-probe"]
        assert Path(calls[0][2]).name == "autocap"
        calls, _ = simulate(imported, f"3\n\n{imported}\n\nCLEARED\nRESTORE\n", [state("overlay-probe")])
        assert [c[1] for c in calls] == ["restore", "start-stock"]
        calls, _ = simulate(imported, keys22, [state("unknown-within-write-span")], expected=1)
        assert not calls
        calls, _ = simulate(imported, keys22 + "INSTALL\n", [state("original-stock")], expected=1, fail=1)
        assert [c[1] for c in calls] == ["flash-probe"]
        for observations in ([inspect(stock21)], [inspect(imported), inspect(imported, mode="Dfu", wrong_port=True)],
                             [inspect(imported, hardware="2.5")]):
            calls, _ = simulate(imported, keys22, [], expected=1, inspects=observations)
            assert not calls
        print("PASS restore/reinstall routing, unknown-image rejection, transfer failure and wrong HW/port", flush=True)
    assert before == [inventory(p) for p in stocks]
    print("PASS originals preserved. All device operations in this check were mocked.", flush=True)


def verify_legacy(path, expected):
    import struct
    import zlib
    from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
    data = path.read_bytes()
    count, = struct.unpack_from(">I", data)
    at = 4
    fields = []
    for _ in range(count):
        size, = struct.unpack_from(">I", data, at)
        at += 4
        fields.append(data[at:at+size].decode("utf-16-be"))
        at += size
    size, = struct.unpack_from(">I", data, at)
    cipher = Cipher(algorithms.AES(b"Lh2yfB7n6X7d9a5Z"), modes.ECB()).decryptor()
    plain = cipher.update(data[at+4:at+4+size]) + cipher.finalize()
    declared = int(fields[7])
    assert zlib.crc32(plain[:declared]) == int(fields[6], 16)
    installed = bytearray(plain)
    struct.pack_into("<II", installed, 0x428, declared, int(fields[6], 16))
    assert expected[:len(installed)] == installed
    assert all(b == 255 for b in expected[len(installed):])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("archive", "release", "stock21", "stock22", "stock23", "legacy-firmware", "previous-trial"):
        p.add_argument("--" + name, type=Path, required=True)
    check(**{k: v.resolve(strict=True) for k, v in vars(p.parse_args()).items()})
