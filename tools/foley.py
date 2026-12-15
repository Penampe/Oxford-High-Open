# SPDX-License-Identifier: GPL-3.0-or-later
"""Six eight-second exterior perspectives. All sounds are synthesized.

Run after src/sound.py, or call make(project_root) from Blender.
"""
from pathlib import Path
import wave
import numpy as np

RATE = 48000
LENGTH = 48 * RATE
TAU = 2 * np.pi


def rain_bed(path):
    # Cut between the two bell sequences. Interpolate the 32 kHz original
    # with a windowed sinc kernel at each of the three fractional phases.
    with wave.open(str(path), 'rb') as wav:
        if wav.getparams()[:3] != (2, 2, 32000):
            raise ValueError('Expected the 32 kHz stereo PCM16 from src/sound.py')
        wav.setpos(32000 * 20 - 16)
        src = np.frombuffer(wav.readframes(32000 * 48 + 32), '<i2')
        x = src.reshape(-1, 2).astype(float) / 32768.
    y = np.empty((LENGTH, 2))
    pos = np.arange(-16, 17)
    for phase in range(3):
        f = phase * 2 / 3
        kernel = np.sinc(pos - (f % 1)) * np.hanning(33)
        kernel /= kernel.sum()
        for ch in range(2):
            z = np.correlate(x[:, ch], kernel, mode='valid')
            y[phase::3, ch] = z[int(f)::2]
    return y


def make(root):
    """Write a deterministic, 48 s stereo PCM file. Return its Path."""
    root = Path(root)
    mix = rain_bed(root / 'Rain.wav')
    rng = np.random.default_rng(1749)
    time = np.arange(LENGTH) / RATE
    # Leave a single rain bed running beneath all cuts. The pass at 26 s
    # in the source track is distant and roof-filtered inside the arch.
    level = np.interp(time, [0, 7, 8.2, 15.6, 16.4, 23, 24, 27.6, 28.5,
                             31.5, 32.4, 39.6, 40.5, 48],
                      [.78, .8, .98, .94, .79, .83, .31, .32, 1.05,
                       1.02, .74, .76, .85, .72])
    cover = np.interp(time, [23.5, 24.3, 27.4, 28.3], [0, .9, .9, 0])
    filt = np.hanning(41)
    for c in range(2):
        original = mix[:, c].copy()
        dark = np.convolve(original, filt / filt.sum(), mode='same')
        mix[:, c] = level * (original + (dark - original) * cover)

    def band(n, lo, hi):
        f = np.fft.rfftfreq(n, 1 / RATE)
        shape = (1 - np.exp(-(f / lo)**2)) / (1 + (f / hi)**4)
        a = np.fft.irfft(np.fft.rfft(rng.standard_normal(n)) * shape, n=n)
        return a / a.std()

    def put(start, sound, right=.5):
        # Equal-power panning. The source position can vary within a sound.
        i = round(start * RATE)
        a = sound[:LENGTH - i]
        if np.ndim(right):
            right = right[:len(a)]
        mix[i:i + len(a), 0] += a * np.sqrt(1 - right)
        mix[i:i + len(a), 1] += a * np.sqrt(right)

    # Cherwell. Layer diffuse ripples with short rising bubble resonances.
    t = np.arange(9 * RATE) / RATE
    fall = np.clip((8.5 - t) / 1.4, 0, 1)
    for pan in (.09, .8):
        swish = .017 * band(len(t), 180, 980) + .009 * band(len(t), 880, 4100)
        put(0, swish * fall * (1 + .33 * np.sin(4.4*t + pan*5)), pan)
    x = np.arange(4200) / RATE
    for _ in range(470):
        sec = rng.uniform(.03, 7.98)
        f = rng.uniform(380, 2350)
        v = np.sin(TAU * f * x * (1 + rng.uniform(.3, 3) * x))
        v *= np.exp(-x*rng.uniform(84, 200)) * (1 - np.exp(-x*950))
        put(sec, v * rng.uniform(.004, .047), rng.uniform(.06, .82))

    # Passing bicycle. Tyre hiss widens near the listener. The hub ticks
    # shift in apparent pitch as the rider passes and coasts away.
    t = np.arange(8 * RATE) / RATE
    d = t - 2.08
    pan = .54 - .356 * np.tanh((d-.71) / .63)
    gain = np.minimum(1,np.minimum(t,8-t)*1.3) / np.sqrt(1 + (d / .51)**2)
    hiss = .042 * band(len(t), 380, 3760) + .017 * band(len(t), 76, 335)
    put(8, gain * hiss * (1 + .1 * np.sin(16*t)), pan)
    x = np.arange(1200) / RATE
    tick = (.7*np.sin(TAU*2475*x) + .48*np.sin(TAU*3841*x)) * np.exp(-x*710)
    sec = 1.15
    while sec < 7.64:
        i = round(sec * RATE)
        put(8 + sec, tick * gain[i] * rng.uniform(.032, .086), pan[i])
        sec += (1 + .032*np.tanh((sec-2.08)*2)) / (33.7 - sec*.62)

    # Drops on a taut umbrella canopy and heel-to-toe steps on wet stone.
    x = np.arange(3120) / RATE
    for _ in range(375):
        sec = rng.uniform(15.86, 23.96)
        f = rng.uniform(370, 925)
        drop = np.sin(TAU*f*x*(1 - 2*x))*np.exp(-x*148)
        drop += .48 * rng.standard_normal(len(x)) * np.exp(-x*810)
        put(sec, drop * rng.uniform(.012, .073), rng.uniform(.06, .94))
    x = np.arange(13440) / RATE
    for j in range(29):
        sec = 16.33 + .531*j + rng.normal(0, .017)
        pan = .5 + (-1)**j * .14
        inside = 23.85 < sec < 28.05
        heel = .063*band(len(x), 68, 192)*np.exp(-32*x)
        heel += .022*band(len(x), 680, 2260)*np.exp(-49*x)
        toe = .015 * band(len(x), 330, 1320) * np.exp(-((x-.116)/.04)**2)
        if not inside:
            toe += .015*band(len(x), 1150, 6900)*np.exp(-((x-.07)/.05)**2)
        step = (heel + toe) * np.clip(x*530, 0, 1) * rng.uniform(.72, 1.12)
        put(sec, step, pan)
        if inside:
            for delay, gain, side in [(.021, .44, .22), (.057, .29, .76), (.102, .16, .4)]:
                put(sec+delay, gain*step, side)

    # Two vehicles heard through the opening at the far end of the lane.
    t = np.arange(10 * RATE) / RATE
    for peak, freq, side in [(3.54, 82, 1), (6.37, 117, -1)]:
        d = t-peak
        gain = np.exp(-(d/1.84)**2) * np.clip(np.minimum(t, 10-t), 0, 1)
        phase = TAU*freq*(t-.029*np.sqrt(d*d+.91))
        road = .026*band(len(t), 57, 377) + .012*band(len(t), 256, 1410)
        v = road + .014*np.sin(phase) + .007*np.sin(2*phase)
        put(31, v*gain, .52 + side*.24*np.tanh(d))

    # An imagined two-bell exchange at Carfax. Split the stronger partials
    # slightly, then add early returns from the two street walls.
    for start, note in [(40.68, 293.66), (43.24, 220.)]:
        x = np.arange(LENGTH - round(start*RATE)) / RATE
        bell = np.zeros_like(x)
        for ratio, amp, decay in [(.5,.036,.53), (1,.061,.66), (1.197,.028,.9),
                                  (1.497,.026,.8), (2.003,.026,1.1),
                                  (2.735,.018,1.6), (3.026,.014,2.6),
                                  (4.185,.012,3.2), (5.3,.01,5.1)]:
            phase = TAU*note*ratio*x
            v = np.sin(phase) + .28*np.sin(phase + TAU*rng.uniform(.46,1.4)*x)
            bell += amp*v*np.exp(-decay*x)
        bell *= 1-np.exp(-x*153)
        put(start, bell, .43)
        for delay, pan, gain in [(.048,.82,.25),(.091,.16,.18),(.153,.61,.1)]:
            put(start + delay, gain*bell, pan)

    edge = np.clip(np.minimum(time/.72, (48-time)/1.55), 0, 1)
    mix *= (.5 - .5*np.cos(np.pi*edge))[:, None]
    mix *= min(.055 / np.sqrt(np.mean(mix**2)), .63 / np.max(np.abs(mix)))
    dest = root / 'proofs' / 'Foley.wav'
    dest.parent.mkdir(exist_ok=True, parents=True)
    with wave.open(str(dest), 'wb') as wav:
        wav.setparams((2, 2, RATE, LENGTH, 'NONE', ''))
        wav.writeframes(np.rint(mix*32767).astype('<i2').tobytes())
    return dest


if __name__ == '__main__':
    print(make(Path(__file__).resolve().parents[1]))
