# A suppressed rifle shot in layers (2026-12-10, Andy picked "gun look and sound" for the lift street): the layers
# play together near the shooter and drop out with distance, so a shot reads differently from beside the gun, down
# the street, and three blocks off. Also the soft whiz of a subsonic round going past.
#   sd_report: the can's muffled cough (a low thump and the gas hiss through the baffles)
#   sd_mech:   the action cycling (the carrier slamming back and home): heard only up close, it is most of what a
#              suppressed shot sounds like beside the gun
#   sd_tail:   the street throwing the shot back: a dark slap-back and reverb, what carries far
#   bullet_whiz: a .22 (subsonic) going past: no crack, a short falling whoosh
# Run: python3 suppressed.py -> out/*.ogg   (pip install pedalboard). Helpers from synth.py and street.py's street().
import ast, os, numpy as np
from pedalboard import Pedalboard, Reverb, Delay, LowpassFilter
HERE = os.path.dirname(os.path.abspath(__file__))
tree = ast.parse(open(os.path.join(HERE, "synth.py")).read())
tree.body = [n for n in tree.body if isinstance(n, (ast.Import, ast.ImportFrom, ast.FunctionDef, ast.Assign))]
ns = {"__file__": os.path.join(HERE, "synth.py")}
exec(compile(tree, "synth.py", "exec"), ns)
globals().update({k: v for k, v in ns.items() if not k.startswith("__")})
os.makedirs(OUT, exist_ok=True)
def at(sec, x): return np.concatenate([np.zeros(int(sec * SR)), x])
def E(x, **k): return x * env(len(x), **k)
def ring(sec, f, partials=(1.0, 2.76, 5.4, 8.9), decay=0.08, amps=(1, 0.6, 0.35, 0.2)):
    tt = t(sec); out = np.zeros(len(tt))
    for p, a in zip(partials, amps):
        out += a * np.sin(2 * np.pi * f * p * tt) * np.exp(-tt / (decay / (0.6 + p * 0.25)))
    return out
def board(x, *fx, tail=0.0):
    x = np.concatenate([x, np.zeros(int(SR * tail))]).astype(np.float32)
    return Pedalboard(list(fx))(x, SR).astype(np.float64)

# the report: a hard low thump, the hiss of gas through the baffles, a faint ping of the can
thump = E(tone(0.09, 130, 55), a=0.0006, d=0.085) * 1.0
body = E(lowpass(noise(0.07), 700), a=0.0004, d=0.06) * 0.9
hiss = at(0.004, E(bandpass(noise(0.14), 900, 3800), a=0.002, d=0.13) * 0.35)
can = ring(0.25, 1900, partials=(1.0, 2.4), decay=0.05, amps=(1, 0.5)) * 0.06
save("sd_report", board(mix(thump, body, hiss, can), Delay(delay_seconds=0.07, feedback=0.2, mix=0.12),
                        Reverb(room_size=0.35, damping=0.7, wet_level=0.12, dry_level=1.0), LowpassFilter(cutoff_frequency_hz=6500), tail=0.25))

# the action: carrier back (a click and a scrape), carrier home (a heavier clack), a little spring ring between
back = mix(E(bandpass(noise(0.01), 2500, 9000), a=0.0002, d=0.01) * 0.8, ring(0.08, 2300, decay=0.02) * 0.25,
           at(0.008, E(bandpass(noise(0.03), 1500, 5000), a=0.002, d=0.028) * 0.25))
home = at(0.058, mix(E(bandpass(noise(0.012), 1200, 7000), a=0.0002, d=0.012) * 1.0, ring(0.12, 1650, decay=0.03) * 0.35,
                     E(lowpass(noise(0.02), 500), a=0.0003, d=0.02) * 0.5))
spring = at(0.01, E(tone(0.05, 3100, 2900), a=0.003, d=0.045) * 0.05)
save("sd_mech", mix(back, home, spring))

# the street's answer: what is left of the shot a block away
slap = mix(E(lowpass(noise(0.05), 500), a=0.001, d=0.05) * 0.8, E(tone(0.08, 90, 50), a=0.001, d=0.07) * 0.6)
save("sd_tail", board(slap, Delay(delay_seconds=0.12, feedback=0.35, mix=0.45),
                      Reverb(room_size=0.85, damping=0.75, wet_level=0.6, dry_level=0.25, width=0.8),
                      LowpassFilter(cutoff_frequency_hz=1800), tail=1.6))

# a subsonic round going past: air torn without a crack, falling as it goes away
w = bandpass(noise(0.22), 500, 2600) * np.sin(np.pi * np.linspace(0, 1, int(SR * 0.22))) ** 2
w = w * (0.6 + 0.4 * np.sin(2 * np.pi * np.cumsum(np.linspace(900, 380, len(w))) / SR))
save("bullet_whiz", E(w, a=0.03, d=0.19) * 0.7)
