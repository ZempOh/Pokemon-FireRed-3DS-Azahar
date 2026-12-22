"""Run the packaged ARM64 profile selector on a PC. Requires pyelftools and unicorn."""
import hashlib
import io
import json
from pathlib import Path
import sys
import zipfile

from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM
from unicorn.arm64_const import UC_ARM64_REG_LR, UC_ARM64_REG_PC, UC_ARM64_REG_SP, UC_ARM64_REG_X0, UC_ARM64_REG_X2


STOP = 0x30000000


def load_library(apk):
    with zipfile.ZipFile(apk) as archive:
        native = archive.read("lib/arm64-v8a/libpokedaisy.so")
    elf = ELFFile(io.BytesIO(native))
    assert elf["e_machine"] == "EM_AARCH64"
    cpu = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    segments = [s for s in elf.iter_segments() if s["p_type"] == "PT_LOAD"]
    size = max(s["p_vaddr"] + s["p_memsz"] for s in segments)
    cpu.mem_map(0, (size + 4095) & ~4095)
    for segment in segments:
        cpu.mem_write(segment["p_vaddr"], segment.data())
    cpu.mem_map(STOP - 65536, 65536)
    symbols = {sym.name: sym["st_value"] for sym in elf.get_section_by_name(".dynsym").iter_symbols()}
    # Resolve internal calls and let the Android logger return immediately.
    # No guest code is changed. The STOP address is also the logger stub.
    relocations = elf.get_section_by_name(".rela.plt")
    dynamic = elf.get_section(relocations["sh_link"])
    for rel in relocations.iter_relocations():
        sym = dynamic.get_symbol(rel["r_info_sym"])
        address = STOP if sym.name == "__android_log_print" else sym["st_value"]
        if address:
            cpu.mem_write(rel["r_offset"], address.to_bytes(8, "little"))

    def invoke(name, crc=0, *, first=0, limit=10000):
        cpu.reg_write(UC_ARM64_REG_X0, first)
        cpu.reg_write(UC_ARM64_REG_X2, crc)
        cpu.reg_write(UC_ARM64_REG_LR, STOP)
        cpu.reg_write(UC_ARM64_REG_SP, STOP - 16)
        cpu.emu_start(symbols[name], STOP, count=limit)
        assert cpu.reg_read(UC_ARM64_REG_PC) == STOP
        return cpu.reg_read(UC_ARM64_REG_X0)

    return cpu, symbols, invoke, native


def check(apk, fakemon_row=None):
    if not __debug__:
        raise RuntimeError("Run with Python assertions enabled")
    profiles = json.loads(Path(__file__).with_name("scenery-dashboard").joinpath("android.json").read_text("utf8"))["profiles"]
    cpu, symbols, invoke, native = load_library(apk)
    prefix = "Java_com_pokedaisy_app_MgbaCore_"
    capabilities = {}
    passed = []
    for crc, name in profiles:
        value = int(crc, 16)
        assert invoke(prefix + "pkSculptKnows", value) == 1, name
        assert invoke(prefix + "pkSculptKnows", value ^ 1) == 0, name
        select = prefix + "pkSetSculptProfile"
        invoke(select, value)
        assert invoke("pk_sculpt_enabled") == 1, name
        invoke(select, value ^ 1)
        assert invoke("pk_sculpt_enabled") == 0, name
        invoke(select, value)
        invoke(select, 0)
        assert invoke("pk_sculpt_enabled") == 0, name
        capabilities[crc] = {fn: bool(invoke(prefix + fn, value)) for fn in
                             ("pkWideVoxelKnows", "pkWideKnows", "pkFieldKnows", "pkWideSpriteDetailKnows")}
        passed.append(crc)
    assert invoke(prefix + "pkSculptKnows", 0) == 0
    def register_derived(path):
        import struct
        from unicorn.arm64_const import UC_ARM64_REG_X1, UC_ARM64_REG_X3
        base, values = path.read_text().splitlines()
        row = json.loads(values)
        assert len(row) < 4096 and int(base,16) == 0xdd88761c
        value = 0x5e704d77
        address = STOP - 32768
        cpu.mem_write(address, struct.pack("<%di" % len(row), *row))
        cpu.reg_write(UC_ARM64_REG_X0, value)
        cpu.reg_write(UC_ARM64_REG_X1, int(base, 16))
        cpu.reg_write(UC_ARM64_REG_X2, address)
        cpu.reg_write(UC_ARM64_REG_X3, len(row))
        cpu.reg_write(UC_ARM64_REG_LR, STOP)
        cpu.reg_write(UC_ARM64_REG_SP, STOP - 16)
        cpu.emu_start(symbols["pk_wide_add_derived"], STOP, count=10000)
        assert cpu.reg_read(UC_ARM64_REG_PC)==STOP and cpu.reg_read(UC_ARM64_REG_X0)==1
        assert invoke(prefix + "pkWideKnows", value)
        assert invoke(prefix + "pkFieldKnows", value)
        print('Fakemon derived registration and field lookup passed',file=sys.stderr)
    if fakemon_row is not None:
        register_derived(fakemon_row)
    return {"apk": hashlib.sha256(apk.read_bytes()).hexdigest(),
            "library": hashlib.sha256(native).hexdigest(), "recognized": passed, "capabilities": capabilities}


if __name__ == "__main__":
    print(json.dumps(check(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv) > 2 else None), indent=2))
