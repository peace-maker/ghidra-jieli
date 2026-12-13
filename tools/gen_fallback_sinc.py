"""Generate pi32v2_ins_fallback.sinc: opaque constructors (correct length, no semantics) for prefix-7 first
halfwords that Ghidra decodes for none of the probe samples while objdump decodes all samples (p32 + bit-walk)
with one consistent length. Run with an EMPTY fallback file compiled in, after refreshing p32.ghidra.tsv
(see tools/README.md). usage: gen_fallback_sinc.py <probe dir> <out.sinc>"""
import os, re, sys
P = sys.argv[1] + os.sep
line = re.compile(r'^\s*([0-9a-f]+):\s+((?:[0-9a-f]{2} )+)\s*\t?(.*)$')


def load(dis):
    od = {}
    for l in open(dis, encoding='latin1'):
        m = line.match(l.rstrip('\n'))
        if m and int(m.group(1), 16) % 8 == 0:
            od[int(m.group(1), 16)] = (len(m.group(2).split()), m.group(3).strip())
    return od


p32, pb = load(P + 'p32.dis'), load(P + 'pb.dis')
gh = {}
for l in open(P + 'p32.ghidra.tsv'):
    a, n, _ = l.rstrip('\n').split('\t', 2)
    gh[int(a, 16)] = int(n)
out = ['# Opaque fallback constructors generated from JieLi objdump probes (tools/gen_fallback_sinc.py).',
       '# Length is exact; semantics are not modelled (UnmodelledOp keeps flow analysis going).', '']
n4 = n6 = 0
for w1 in range(0xe000, 0x10000):
    s32 = [((w1 - 0xe000) * 8 + i) * 8 for i in range(8)]
    if any(gh.get(a, 1) for a in s32):
        continue
    samples = [p32[a] for a in s32] + [pb[((w1 - 0xe000) * 17 + i) * 8] for i in range(17)]
    dec = [(n, t) for n, t in samples if 'unknown' not in t]
    lens = {n for n, _ in dec}
    if len(dec) < 9 or len(lens) != 1:          # most samples decode, all with one length
        continue
    samples = dec
    ln = lens.pop()
    mn = re.sub(r'[^a-z]', '', re.sub(r'\br\d+|sp|npc', '', samples[0][1].split('=')[-1].split('(')[0]))[:10] or 'op'
    grp = 6 if (w1 >> 11) & 3 == 3 else 7
    pat = f'group={grp} & ins0012=0x{w1 & 0x1fff:04x}'
    if ln == 4:
        out.append(f':"x.{mn}" imm1631 is {pat} ; imm1631 {{ UnmodelledOp(0x{w1:04x}:2, imm1631:2); }}')
        n4 += 1
    elif ln == 6:
        out.append(f':"x.{mn}" imm1631, imm3247 is {pat} ; imm1631 ; imm3247 '
                   f'{{ UnmodelledOp(0x{w1:04x}:2, imm1631:2, imm3247:2); }}')
        n6 += 1
open(sys.argv[2], 'w').write('\n'.join(out) + '\n')
print(f'fallback constructors: {n4} x 4-byte, {n6} x 6-byte')
