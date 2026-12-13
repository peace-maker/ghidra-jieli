"""Wrap a raw pi32v2 image in a minimal ELF32 (one executable PROGBITS section) for the JieLi llvm-objdump.
e_machine/e_flags are copied from an object inside a toolchain archive (read only, nothing executed).
usage: mkelf.py <archive.a> <raw.bin> <load addr hex> <out.elf>"""
import struct, sys

ar, raw, addr, out = sys.argv[1], sys.argv[2], int(sys.argv[3], 16), sys.argv[4]

# --- find the first ELF member in the ar archive
a = open(ar, 'rb').read()
assert a[:8] == b'!<arch>\n'
p, ref = 8, None
while p + 60 <= len(a):
    size = int(a[p + 48:p + 58].strip())
    body = a[p + 60:p + 60 + size]
    if body[:4] == b'\x7fELF':
        ref = body
        break
    p += 60 + size + (size & 1)
assert ref, 'no ELF member found'
e_machine, = struct.unpack_from('<H', ref, 18)
e_flags, = struct.unpack_from('<I', ref, 36)
print(f'reference object: e_machine=0x{e_machine:x} e_flags=0x{e_flags:x}')

code = open(raw, 'rb').read()
shstr = b'\0.text\0.shstrtab\0'
ehsize, shentsize = 52, 40
off_code = ehsize
off_shstr = off_code + len(code)
off_sh = (off_shstr + len(shstr) + 3) & ~3
elf = bytearray()
elf += b'\x7fELF' + bytes([1, 1, 1, 0]) + bytes(8)
elf += struct.pack('<HHIIIIIHHHHHH', 1, e_machine, 1, addr, 0, off_sh, e_flags, ehsize, 0, 0, shentsize, 3, 2)
elf += code + shstr
elf += bytes(off_sh - len(elf))
elf += bytes(shentsize)                                                                  # null section
elf += struct.pack('<IIIIIIIIII', 1, 1, 0x6, addr, off_code, len(code), 0, 0, 2, 0)        # .text AX
elf += struct.pack('<IIIIIIIIII', 7, 3, 0, 0, off_shstr, len(shstr), 0, 0, 1, 0)           # .shstrtab
open(out, 'wb').write(elf)
print('wrote', out, len(elf), 'bytes')
