"""Turn a JieLi objdump listing into the instruction list CompareDecode.java reads: addr(hex) \t bytes(hex) \t text.
Bytes objdump cannot decode are left out. usage: dis2tsv.py <objdump -d output> <out.tsv>"""
import re, sys

line = re.compile(r'^\s*([0-9a-f]+):\s+((?:[0-9a-f]{2} )+)\s*\t?(.*)$')
with open(sys.argv[2], 'w') as out:
    for l in open(sys.argv[1], encoding='latin1'):
        m = line.match(l.rstrip('\n'))
        if m and 'unknown instruction' not in m.group(3):
            out.write(f'{m.group(1)}\t{"".join(m.group(2).split())}\t{m.group(3).strip()}\n')
