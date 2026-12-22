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


def check(apk):
    profiles = json.loads(Path(__file__).with_name("scenery-dashboard").joinpath("android.json").read_text("utf8"))["profiles"]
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
    stop = 0x30000000
    cpu.mem_map(stop - 65536, 65536)
    symbols = {sym.name: sym["st_value"] for sym in elf.get_section_by_name(".dynsym").iter_symbols()}
    # Resolve internal calls and let the Android logger return immediately.
    # No guest code is changed. The stop address is also the logger stub.
    relocations = elf.get_section_by_name(".rela.plt")
    dynamic = elf.get_section(relocations["sh_link"])
    for rel in relocations.iter_relocations():
        sym = dynamic.get_symbol(rel["r_info_sym"])
        address = stop if sym.name == "__android_log_print" else sym["st_value"]
        if address:
            cpu.mem_write(rel["r_offset"], address.to_bytes(8, "little"))
    prefix = "Java_com_pokedaisy_app_MgbaCore_"

    def invoke(name, crc=0):
        cpu.reg_write(UC_ARM64_REG_X0, 0)
        cpu.reg_write(UC_ARM64_REG_X2, crc)
        cpu.reg_write(UC_ARM64_REG_LR, stop)
        cpu.reg_write(UC_ARM64_REG_SP, stop - 16)
        cpu.emu_start(symbols[name], stop, count=10000)
        assert cpu.reg_read(UC_ARM64_REG_PC) == stop
        return cpu.reg_read(UC_ARM64_REG_X0)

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
    return {"apk": hashlib.sha256(apk.read_bytes()).hexdigest(),
            "library": hashlib.sha256(native).hexdigest(), "recognized": passed, "capabilities": capabilities}


if __name__ == "__main__":
    print(json.dumps(check(Path(sys.argv[1])), indent=2))
