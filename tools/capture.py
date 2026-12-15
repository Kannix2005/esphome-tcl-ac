# Usage: capture.py <device.yaml> <ip> <seconds> [outfile]
# Records UART frames (both directions, needs `uart: debug:` and logger level VERBOSE on the device)
# and climate/sensor states through the ESPHome native API. Requires aioesphomeapi.
import asyncio, re, sys, time, json
from aioesphomeapi import APIClient, LogLevel
Y = open(sys.argv[1]).read()
key = re.search(r'encryption:\s*\n\s*key:\s*"?([A-Za-z0-9+/=]{40,})', Y).group(1)
IP = sys.argv[2]
dur = float(sys.argv[3]); out = open(sys.argv[4], 'a') if len(sys.argv) > 4 else None
def emit(o):
    o['t'] = round(time.time(), 2); s = json.dumps(o, ensure_ascii=False)
    if out: out.write(s + '\n'); out.flush()
    else: print(s)
async def main():
    c = APIClient(IP, 6053, None, noise_psk=key); await c.connect(login=True)
    ents, _ = await c.list_entities_services(); names = {e.key: e.object_id for e in ents}
    def st(s):
        n = names.get(s.key, '?')
        if isinstance(getattr(s, 'state', None), float): emit({'k': 's', 'n': n, 'v': round(s.state, 2)})
        elif hasattr(s, 'mode') and hasattr(s, 'target_temperature'): emit({'k': 'c', 'mode': int(s.mode), 'tgt': s.target_temperature, 'cur': s.current_temperature, 'fan': int(s.fan_mode or 0), 'swing': int(s.swing_mode), 'preset': int(s.preset or 0)})
    c.subscribe_states(st)
    def log(m):
        t = re.sub(r'\x1b\[[0-9;]*m', '', m.message.decode('utf-8', 'replace'))
        mm = re.search(r'uart_debug[^\]]*\]:\s*(<<<|>>>)\s*([0-9A-F:]+)', t)
        if mm: emit({'k': 'rx' if mm.group(1) == '<<<' else 'tx', 'h': mm.group(2).replace(':', '')})
        elif 'tcl_ac' in t and ('[I]' in t or '[W]' in t or '[E]' in t): emit({'k': 'log', 'm': t.strip()[:200]})
    c.subscribe_logs(log, log_level=LogLevel.LOG_LEVEL_VERBOSE)
    await asyncio.sleep(dur); await c.disconnect()
asyncio.run(main())
