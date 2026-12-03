"""Exercise exact HW2.2 loader instructions offline with simplified flash MMIO."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB, UC_MODE_MCLASS, UC_HOOK_CODE, UC_HOOK_MEM_WRITE
from unicorn.arm_const import UC_ARM_REG_SP, UC_ARM_REG_LR, UC_ARM_REG_PC, UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2

LOADER = "5455caef1fce60b07c997f0713b9a26449fe0ff72f4815cee66d8a572ba4b6d9"


def check(loader, bundle, output):
    image = loader.read_bytes()
    assert len(image) == 0x3ffc and hashlib.sha256(image).hexdigest() == LOADER
    def machine():
        cpu = Uc(UC_ARCH_ARM, UC_MODE_THUMB | UC_MODE_MCLASS)
        cpu.mem_map(0, 0x80000)
        cpu.mem_write(0, b"\xff" * 0x80000)
        cpu.mem_write(4, image)
        cpu.mem_map(0x1fff8000, 0x2f000)
        cpu.mem_map(0x200f0000, 0x1000)
        cpu.mem_map(0xe000e000, 0x1000)
        cpu.mem_map(0x40010000, 0x1000)
        cpu.mem_map(0x42000000, 0x1000000)
        cpu.mem_write(0x40010410, struct.pack("<I", 0x110))
        cpu.reg_write(UC_ARM_REG_SP, 0x20020000)
        cpu.emu_start(0xfd, 0x114, count=1000000)
        assert cpu.reg_read(UC_ARM_REG_PC) == 0x114
        return cpu

    def call(cpu, entry, *arguments):
        cpu.reg_write(UC_ARM_REG_SP, 0x20020000)
        cpu.reg_write(UC_ARM_REG_LR, 0x801)
        for reg, value in zip((UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2), arguments):
            cpu.reg_write(reg, value)
        cpu.emu_start(entry | 1, 0x800, count=1000000)
        assert cpu.reg_read(UC_ARM_REG_PC) == 0x800
        return cpu.reg_read(UC_ARM_REG_R0)

    cases = []
    for start, end, accepted in ((0x4000, 0x78000, True), (0x74000, 0x78000, True),
                                  (0x3fff, 0x78000, False), (0x4000, 0x80000, False)):
        cpu = machine()
        sectors = []
        def erase(uc, access, address, size, value, user):
            if address < 0x80000:
                assert 0x4000 <= address < 0x78000 and size == 4 and value == 0x12345678
                sectors.append(address)
        cpu.hook_add(UC_HOOK_MEM_WRITE, erase)
        assert (call(cpu, 0x3f0, start, end) == 0) == accepted
        assert sectors == (list(range(start, end, 0x2000)) if accepted else [])
        cases.append([start, end, accepted])
    cpu = machine()
    sample = bytes(range(32))
    cpu.mem_write(0x20010000, sample)
    assert call(cpu, 0x460, 0x74000, 0x74020, 0x20010000) == 0
    assert bytes(cpu.mem_read(0x74000, 32)) == sample
    expected = (bundle / "expected-overlay-internal.bin").read_bytes()
    baseline = (bundle / "expected-erase-pass-internal.bin").read_bytes()
    assert expected[0x74000:] == baseline[0x74000:]
    cpu = machine()
    cpu.mem_write(0x4000, baseline)
    guard = b"\xa5\x5a" * 0x4000
    cpu.mem_write(0x78000, guard)
    stages = []
    for label, target in (("install", expected), ("restore", baseline)):
        assert call(cpu, 0x3f0, 0x4000, 0x78000) == 0
        # Model the physical erase effect after exercising the native routine.
        cpu.mem_write(0x4000, b"\xff" * 0x74000)
        for at in range(0, 0x74000, 4096):
            chunk = target[at:at+4096]
            cpu.mem_write(0x20010000, chunk)
            assert call(cpu, 0x460, 0x4000+at, 0x4000+at+len(chunk), 0x20010000) == 0
        assert bytes(cpu.mem_read(0x4000, 0x74000)) == target[:0x74000]
        assert bytes(cpu.mem_read(0x78000, 0x8000)) == guard
        assert bytes(cpu.mem_read(4, 0x3ffc)) == image
        stages.append(label)
    reset = struct.unpack_from("<I", expected, 4)[0] & ~1
    boots = []
    for size, accepted in ((0x6f8c0, True), (0x6fffe, True), (0x6ffff, False), (0x73e00, False)):
        cpu = machine()
        cpu.mem_write(0x4000, expected)
        cpu.mem_write(0x4428, struct.pack("<I", size))
        cpu.hook_add(UC_HOOK_CODE, lambda uc, *args: uc.emu_stop(), begin=0x2116, end=0x2116)
        cpu.emu_start(0x20d3, reset, count=1000)
        assert (cpu.reg_read(UC_ARM_REG_PC) == reset) == accepted
        boots.append([size, accepted])
    report = {"hardware_test": False, "usb_access": False, "loader_sha256": LOADER,
              "native_erase_cases": cases, "native_programmed_bytes": len(sample),
              "native_boot_size_cases": boots,
              "native_full_region_programming": stages, "protected_flash_preserved": True,
              "limits": "Simplified flash MMIO. USB authentication, transfer, commit and power loss are not modeled."}
    output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("loader", "bundle", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    check(**vars(parser.parse_args()))
