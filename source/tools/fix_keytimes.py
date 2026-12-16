"""Repairs on/off opacity animations whose windows overlap (keyTimes going backwards is invalid SMIL and the
browser drops the animation). Same merge as sys_panes.window_anim. Usage: python3 tools/fix_keytimes.py page.html ..."""
import re, sys
def r(x): return f'{x:.3f}'.rstrip('0').rstrip('.') if x not in (0, 1) else str(int(x))
def fix(m):
    kt = [float(x) for x in m.group(2).split(';')]; vals = m.group(4).split(';')
    if all(a <= b for a, b in zip(kt, kt[1:])) or (len(kt) - 2) % 4:
        return m.group(0)
    off, on = vals[0], vals[2]
    wins = sorted((kt[i], kt[i + 2]) for i in range(1, len(kt) - 1, 4))
    merged = []
    for s, e in wins:
        if merged and s <= merged[-1][1] + .002: merged[-1] = (merged[-1][0], max(merged[-1][1], e))
        else: merged.append((s, e))
    k2, v2 = [0], [off]
    for s, e in merged: k2 += [s, s + .002, e, e + .002]; v2 += [off, on, on, off]
    k2.append(1); v2.append(off)
    return m.group(1) + ';'.join(r(k) for k in k2) + m.group(3) + ';'.join(v2) + m.group(5)
n = 0
for f in sys.argv[1:]:
    s = open(f, encoding='utf-8').read()
    s2 = re.sub(r'(keyTimes=")([^"]+)(" values=")([^"]+)(")', fix, s)
    if s2 != s:
        open(f, 'w', encoding='utf-8').write(s2); n += 1; print('fixed', f)
print(n, 'files changed')
