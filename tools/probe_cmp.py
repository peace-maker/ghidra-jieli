"""Compare objdump vs Ghidra decoding of slot probes.
usage: probe_cmp.py probe.dis ghidra.tsv stride [show]  -> prints gap groups; writes <ghidra.tsv>.gaps"""
import collections, re, sys

dis, gt, stride = sys.argv[1], sys.argv[2], int(sys.argv[3])
show = int(sys.argv[4]) if len(sys.argv) > 4 else 40
line = re.compile(r'^\s*([0-9a-f]+):\s+((?:[0-9a-f]{2} )+)\s*\t?(.*)$')
od = {}
for l in open(dis, encoding='latin1'):
    m = line.match(l.rstrip('\n'))
    if m:
        a = int(m.group(1), 16)
        if a % stride == 0:
            od[a] = (len(m.group(2).split()), m.group(2).replace(' ', ''), m.group(3).strip())
gh = {}
for l in open(gt):
    a, n, t = l.rstrip('\n').split('\t', 2)
    gh[int(a, 16)] = (int(n), t)


def shape(t):
    t = re.sub(r'<[^>]*>', '', t)
    t = re.sub(r'\br\d+\b', 'rX', t)
    t = re.sub(r'-?\b\d+\b', 'N', t)
    t = re.sub(r'0x[0-9a-f]+', 'N', t)
    return re.sub(r'\s+', ' ', t).strip()


cls = collections.Counter()
groups = collections.defaultdict(list)
for a, (olen, hx, ot) in sorted(od.items()):
    glen, gtxt = gh.get(a, (0, ''))
    ounk = 'unknown' in ot
    if ounk and glen == 0:
        cls['both unknown'] += 1
    elif ounk:
        cls['ghidra only'] += 1
        groups['GHIDRA-ONLY ' + shape(gtxt)].append((a, hx, ot, gtxt))
    elif glen == 0:
        cls['gap'] += 1
        groups[f'GAP {shape(ot)} [{olen}B]'].append((a, hx, ot, gtxt))
    elif glen != olen:
        cls['len mismatch'] += 1
        groups[f'LEN {olen}/{glen} {shape(ot)}'].append((a, hx, ot, gtxt))
    else:
        cls['ok'] += 1
print(dict(cls))
with open(gt + '.gaps', 'w') as f:
    for k, v in sorted(groups.items(), key=lambda kv: -len(kv[1])):
        for a, hx, ot, gtxt in v:
            f.write(f'{k}\t{a:x}\t{hx}\t{ot}\t{gtxt}\n')
for k, v in sorted(groups.items(), key=lambda kv: -len(kv[1]))[:show]:
    print(f'{len(v):5d} {k}')
    for a, hx, ot, gtxt in v[:2]:
        print(f'        {hx:12s} {ot:40s} | {gtxt}')
