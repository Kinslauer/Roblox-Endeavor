# The lift street's sounds (docs/prompts/endeavor-street-mission.md steps 4 and 5): a round's impact per surface, the
# crack of a near miss, the sentries' radio squelch, the low-light eye switching on and off. Synthesized from noise and
# tones (synth.py's helpers); Pedalboard puts the street's echo on the crack and the impacts.
# Run: python3 street.py -> out/*.ogg   (pip install pedalboard)
import ast, os, numpy as np
from pedalboard import Pedalboard, Reverb, Delay, LowpassFilter, Distortion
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
# the street between the towers: a short wet slap-back and a dark tail
def street(x, wet=0.25, room=0.55, tail=0.6):
    x = np.concatenate([x, np.zeros(int(SR * tail))]).astype(np.float32)
    board = Pedalboard([Delay(delay_seconds=0.09, feedback=0.25, mix=0.18), Reverb(room_size=room, damping=0.6, wet_level=wet, dry_level=1.0, width=0.6),
                        LowpassFilter(cutoff_frequency_hz=9000)])
    return board(x, SR).astype(np.float64)
# concrete: a hard snap, grit falling
save("impact_concrete", street(mix(E(bandpass(noise(0.03), 900, 7000), a=0.0004, d=0.03) * 1.0,
                                   E(lowpass(noise(0.09), 900), a=0.001, d=0.08) * 0.6,
                                   at(0.03, E(bandpass(noise(0.25), 2500, 8000), a=0.01, d=0.24) * 0.18)), wet=0.2))
# metal: a bright ping and a ring
save("impact_metal", street(mix(E(bandpass(noise(0.012), 2500, 10000), a=0.0003, d=0.012) * 0.9,
                                ring(0.45, 1350, decay=0.12) * 0.55, ring(0.3, 2470, partials=(1.0, 3.1), decay=0.05, amps=(1, 0.4)) * 0.3), wet=0.18))
# wood: a dull knock with a crack of splinters
save("impact_wood", street(mix(E(tone(0.07, 240, 160), a=0.0005, d=0.06) * 0.8, E(bandpass(noise(0.05), 600, 3500), a=0.0005, d=0.05) * 0.6,
                               at(0.015, E(bandpass(noise(0.08), 3000, 9000), a=0.002, d=0.07) * 0.2)), wet=0.15))
# water: a plop and a spray
save("impact_water", mix(E(tone(0.09, 520, 1300), a=0.001, d=0.08) * 0.35, E(bandpass(noise(0.2), 1500, 7000), a=0.004, d=0.19) * 0.5,
                         at(0.02, E(lowpass(noise(0.12), 700), a=0.002, d=0.11) * 0.4)))
# a round passing close: a supersonic crack, the street throwing it back
crack = mix(E(highpass(noise(0.006), 2500), a=0.0002, d=0.006) * 1.0, E(bandpass(noise(0.04), 1200, 6000), a=0.0005, d=0.035) * 0.45)
save("bullet_crack", street(crack, wet=0.35, room=0.75, tail=0.9))
# the sentries' radios: a squelch, a burst of garbled carrier, the squelch tail
def squelch(sec): return E(bandpass(noise(sec), 1800, 4500), a=0.002, d=sec * 0.8, s=0.3)
voice = bandpass(noise(0.55), 500, 2800) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 7 * t(0.55)))) * (0.6 + 0.4 * np.sin(2 * np.pi * 3.1 * t(0.55)))
radio = mix(squelch(0.06) * 0.7, at(0.06, E(voice, a=0.01, d=0.5, s=0.6) * 0.5), at(0.62, squelch(0.12) * 0.8))
radio = Pedalboard([Distortion(drive_db=14), LowpassFilter(cutoff_frequency_hz=3400)])(radio.astype(np.float32), SR).astype(np.float64)
save("radio_squelch", radio)
# the low-light eye: a rising whine as it gains up; falling as it shuts down
save("optic_on", mix(E(tone(0.45, 2200, 7400), a=0.02, d=0.42) * 0.18, E(bandpass(noise(0.03), 4000, 9000), a=0.001, d=0.03) * 0.25))
save("optic_off", mix(E(tone(0.25, 6800, 1800), a=0.005, d=0.24) * 0.14, E(bandpass(noise(0.02), 3000, 8000), a=0.001, d=0.02) * 0.2))
