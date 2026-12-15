# Usage: timeline.py <capture.jsonl> [room_sensor_object_id]
# Timeline of the variable status payload bytes next to an external room sensor; prints a row whenever a watched byte changes.
import json, sys, time
W = [2, 3, 4, 5, 12, 13, 14, 24, 25, 28, 29, 30, 31, 32, 33, 34, 35, 40, 44, 45, 50]
dht = None; prev = None; t0 = None; seen = set()
print('  sec  dht  ' + ' '.join(f'{i:>2}' for i in W))
for x in open(sys.argv[1]):
    o = json.loads(x)
    if o['k'] == 's' and o.get('n') == (sys.argv[2] if len(sys.argv) > 2 else 'raum_temperatur'): dht = o['v']
    if o['k'] == 'step': print('   -- ' + json.dumps(o['cmd'], ensure_ascii=False)[:80])
    if o['k'] != 'rx': continue
    b = bytes.fromhex(o['h'])
    if len(b) != 61 or b[3] not in (3, 4): continue
    p = b[5:-1]; t0 = t0 or o['t']
    for i in range(55):
        if i not in W and prev is not None and p[i] != full[i] and i not in seen: seen.add(i)
    full = p
    row = tuple(p[i] for i in W)
    if row != prev:
        print(f'{o["t"]-t0:5.0f} {dht or 0:5.1f} ' + ' '.join(f'{v:02X}' for v in row)); prev = row
print('other changing bytes:', sorted(seen))
