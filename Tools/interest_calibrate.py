"""Suggest per-entity InterestNorm values from playtest logs (plain Python 3; run outside or inside the editor).

Every run prints one line per entity that appeared, when the finale starts (or at Finish without a finale):
    [Sculpt] INTEREST Choir present=180.2 look=20.1 near=95.3 inside=60.0 aligned=0.0 norm=1.0 score=93.6 rate=0.52
This script collects those lines from Saved/Logs/*.log (the current log and the -backup- copies Unreal keeps),
and for each entity computes the RAW engagement rate of every run:  score / norm / present
(= how much of that entity's own interaction the participant did per second it was there, before calibration).

Suggested InterestNorm = (median raw rate over all entities) / (median raw rate of this entity), so an AVERAGE
participant ends up with the same rate on every entity; then the favourite reflects a real preference instead of
which entity's interaction is naturally "stickier". Set it on each entity Blueprint (Class Defaults > Interest >
InterestNorm). Also shows each entity's signal mix (seconds per second present) to sanity-check the weights.

Usage:  python Tools/interest_calibrate.py [--logs DIR] [--min-present 20] [--since 2026.12.07]
Use --since (date prefix as in the log timestamps) to skip runs from before the weights last changed.
Unreal only keeps a few backup logs: copy Saved/Logs somewhere after each playtest day if you want more runs.
"""
import argparse, glob, os, re, statistics as st
from collections import defaultdict

LINE = re.compile(r'^\[(?P<ts>[\d.\-:]+)\]\[\s*(?P<frame>\d+)\].*\[Sculpt\] INTEREST (?P<type>\w+) (?P<kv>.*)$')
KV = re.compile(r'(\w+)=([-\d.eE+]+)')


def runs(log_dir, since):
    out = []   # [(key, type, values)]
    for path in sorted(glob.glob(os.path.join(log_dir, '*.log'))):
        with open(path, encoding='utf-8', errors='replace') as f:
            for line in f:
                m = LINE.match(line.strip())
                if not m or (since and m['ts'] < since):
                    continue
                vals = {k: float(v) for k, v in KV.findall(m['kv'])}
                out.append(((m['ts'][:19], m['frame']), m['type'], vals))
    seen, uniq = set(), []
    for key, t, v in out:   # the same run can be in the live log and a backup copy
        if (key, t) not in seen:
            seen.add((key, t)); uniq.append((key, t, v))
    return uniq


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser()
    ap.add_argument('--logs', default=os.path.join(here, '..', 'Saved', 'Logs'))
    ap.add_argument('--min-present', type=float, default=20.0, help='ignore entities present less than this (s)')
    ap.add_argument('--since', default='', help='only log timestamps >= this prefix, e.g. 2026.12.07')
    a = ap.parse_args()
    rows = runs(a.logs, a.since)
    if not rows:
        print('No "[Sculpt] INTEREST" lines found in', os.path.abspath(a.logs)); return
    raw, mix = defaultdict(list), defaultdict(lambda: defaultdict(list))
    for _, t, v in rows:
        p = v.get('present', 0.0)
        if p < a.min_present:
            continue
        raw[t].append(v['score'] / max(v.get('norm', 1.0), 1e-6) / p)
        for s in ('look', 'near', 'inside', 'aligned'):
            mix[t][s].append(v.get(s, 0.0) / p)
    if not raw:
        print('No entity was present long enough (--min-present).'); return
    med = {t: st.median(r) for t, r in raw.items()}
    target = st.median(med.values())
    print(f'{len({k for k, _, _ in rows})} runs, {len(rows)} entity lines. Target raw rate (median of medians) = {target:.3f}\n')
    print(f'{"entity":<12}{"runs":>5}{"raw rate":>10}{"InterestNorm":>14}   signal mix per second present (median)')
    for t in sorted(med, key=med.get):
        m = '  '.join(f'{s} {st.median(mix[t][s]):.2f}' for s in ('look', 'near', 'inside', 'aligned'))
        sug = target / med[t] if med[t] > 0 else float('nan')
        print(f'{t:<12}{len(raw[t]):>5}{med[t]:>10.3f}{sug:>14.2f}   {m}')
    if min(len(r) for r in raw.values()) < 5:
        print('\nFewer than 5 runs for some entities: treat these numbers as a first hint, not a calibration.')


if __name__ == '__main__':
    main()
