"""Build probe images for comparing Ghidra's pi32v2 decoding with JieLi objdump. Each probe is a raw image of
8-byte slots [w1][w2][w3][w4] (little-endian halfwords, padded with 0x0000 = nop), so every slot starts a
fresh instruction.

usage: mkprobe.py <kind> <out.bin> [args]
  p16                    all 65536 first halfwords
  p32                    first halfwords 0xe000-0xffff, each with 8 second halfwords
  bits <w1,..|all> [--third]
                         chosen first halfwords (all = 0xe000-0xffff), second halfword 0 and each single bit;
                         with --third the third halfword is walked too
  list <spec>...         'w1:lo-hi' (range of second halfwords) or 'w1:w2[:w3]'
"""
import struct, sys

SECOND = [0x0000, 0xffff, 0x5a5a, 0xa5a5, 0x1234, 0x8001, 0x00ff, 0xff00]


def slot(*words):
    return struct.pack('<4H', *(list(words) + [0] * (4 - len(words))))


def p16(_):
    return [slot(w) for w in range(0x10000)]


def p32(_):
    return [slot(w1, w2) for w1 in range(0xe000, 0x10000) for w2 in SECOND]


def bits(args):
    w1s = range(0xe000, 0x10000) if args[0] == 'all' else [int(x, 16) for x in args[0].split(',')]
    vals = [0] + [1 << i for i in range(16)]
    out = []
    for w1 in w1s:
        out += [slot(w1, v) for v in vals]
        if '--third' in args:
            out += [slot(w1, 0, v) for v in vals[1:]]
    return out


def listed(args):
    out = []
    for spec in args:
        parts = spec.split(':')
        w1 = int(parts[0], 16)
        if '-' in parts[1]:
            lo, hi = (int(x, 16) for x in parts[1].split('-'))
            out += [slot(w1, w2) for w2 in range(lo, hi + 1)]
        else:
            out.append(slot(w1, *(int(x, 16) for x in parts[1:])))
    return out


if len(sys.argv) < 3 or sys.argv[1] not in ('p16', 'p32', 'bits', 'list'):
    sys.exit(__doc__)
slots = {'p16': p16, 'p32': p32, 'bits': bits, 'list': listed}[sys.argv[1]](sys.argv[3:])
open(sys.argv[2], 'wb').write(b''.join(slots))
print(len(slots), 'slots')
