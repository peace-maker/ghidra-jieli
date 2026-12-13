# pi32v2: checking the module against JieLi's objdump

JieLi's Linux toolchain ships an `objdump` for pi32v2 (`pi32v2/bin/objdump`). These tools use it as the
reference: they build probe images that contain every encoding of interest, let objdump and Ghidra decode
them, and compare the results. `pi32v2_ins_pushpop.sinc` and `pi32v2_ins_fallback.sinc` are generated from
these probes.

Nothing from the toolchain is executed except `objdump`, and nothing from it is copied into this
repository. `mkelf.py` only reads `e_machine` and `e_flags` from an object in one of its archives.

## Probes

`mkprobe.py` builds raw images of 8-byte slots `[w1][w2][w3][w4]` (little-endian halfwords, padded with
`0x0000` = `nop`), so every slot starts with a fresh instruction:

| command | probe |
|---|---|
| `mkprobe.py p16 p16.bin` | all 65536 first halfwords |
| `mkprobe.py p32 p32.bin` | first halfwords 0xe000-0xffff, each with 8 second halfwords |
| `mkprobe.py bits pb.bin all` | first halfwords 0xe000-0xffff, second halfword 0 and each single bit |
| `mkprobe.py list out.bin 'w1:lo-hi' ...` | chosen first halfwords with a range of second halfwords |

```sh
T=<toolchain>/pi32v2
python3 tools/mkprobe.py p16 p16.bin
python3 tools/mkelf.py $T/lib/r1/libc.a p16.bin 0 p16.elf
$T/bin/objdump -d p16.elf > p16.dis
```

Ghidra's side, with the module installed. `ghidra_scripts/DecodeSlots.java` writes
`addr, length (0 = undecodable), text` for every slot:

```sh
$GHIDRA/support/analyzeHeadless <project dir> probe -import p16.bin \
  -processor pi32v2:LE:32:default -loader BinaryLoader -noanalysis \
  -scriptPath ghidra_scripts -postScript DecodeSlots.java p16.ghidra.tsv 8
python3 tools/probe_cmp.py p16.dis p16.ghidra.tsv 8
```

`probe_cmp.py` counts slots where both agree, where only Ghidra or only objdump decodes, and prints the
first halfwords of the gaps grouped together.

## Generated files

- `gen_pushpop_sinc.py p16.dis data/languages/pi32v2_ins_pushpop.sinc`: every 16-bit push/pop encoding
  with the register list objdump prints for it.
- `gen_fallback_sinc.py <probe dir> data/languages/pi32v2_ins_fallback.sinc`: opaque constructors for
  first halfwords 0xe000-0xffff that objdump decodes with one consistent length while Ghidra decodes none
  of the samples. It reads `p32.dis`, `pb.dis` and `p32.ghidra.tsv`; make the latter with an empty
  fallback file compiled in, or the result only covers what is still missing.

## Floating point

objdump does not decode the FPU instructions, but JieLi's clang emits them. `fpu_probe.c` isolates each
operation, conversion and compare; `pi32v2_ins_float.sinc` was worked out from its compiled code:

```sh
$T/bin/clang -target pi32v2 -mcpu=r5 -Xclang -target-feature -Xclang +fprev2 -O2 -c tools/fpu_probe.c
$T/bin/objdump -d fpu_probe.o
```

## Real firmware

`ghidra_scripts/CompareDecode.java` decodes, at every address of objdump's linear sweep, the instruction
Ghidra sees there and reports undecodable instructions and length differences. Load the firmware into
Ghidra at the address objdump used, then:

```sh
$T/bin/objdump -d firmware.elf > firmware.dis
python3 tools/dis2tsv.py firmware.dis firmware.tsv
$GHIDRA/support/analyzeHeadless <project dir> <project> -process <program> -noanalysis -readOnly \
  -scriptPath ghidra_scripts -postScript CompareDecode.java firmware.tsv compare.tsv
```
