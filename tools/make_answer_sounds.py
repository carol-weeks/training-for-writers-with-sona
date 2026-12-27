#!/usr/bin/env python3
"""Makes the sounds for quiz answers, from nothing but arithmetic.
Copyright (C) 2026 Carol and Josh (jhdrummer3). AGPL-3.0 or later.

answer_right: a bright bell that climbs. answer_wrong: two soft low notes that
go down. answer_again: two short middle notes, for "try once more".
24-bit, 48,000 Hz, stereo.   Run: python3 tools/make_answer_sounds.py"""
import math, os, wave

RATE = 48000
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def note(buf, start, freq, length, decay, parts, pan):
    """Adds one note. parts: (multiple, loudness, how much faster it fades)."""
    first = int(start * RATE)
    left, right = math.cos(pan * math.pi / 2), math.sin(pan * math.pi / 2)
    n = int(length * RATE)
    for i in range(n):
        t = i / RATE
        v = sum(a * math.sin(2 * math.pi * freq * m * t) * math.exp(-t * f / decay) for m, a, f in parts)
        v *= min(1, t / 0.004) * min(1, (n - i) / (0.03 * RATE))
        buf[first + i][0] += v * left
        buf[first + i][1] += v * right

def save(name, seconds, notes, peak):
    buf = [[0.0, 0.0] for _ in range(int(seconds * RATE))]
    for a in notes:
        note(buf, *a)
    k = peak / max(abs(x) for f in buf for x in f)
    data = b"".join(int(x * k * 8388607).to_bytes(3, "little", signed=True) for f in buf for x in f)
    with wave.open(os.path.join(HERE, "sounds", name + ".wav"), "wb") as w:
        w.setnchannels(2); w.setsampwidth(3); w.setframerate(RATE); w.writeframes(data)

BELL = [(1, 1.0, 1), (2, 0.45, 1.6), (3, 0.18, 2.5), (4.2, 0.08, 4)]
WOOD = [(1, 1.0, 1), (2, 0.6, 1.4), (3, 0.35, 2), (4, 0.15, 3)]
save("answer_right", 0.85, [(0.00, 523.25, 0.40, 0.16, BELL, 0.35), (0.10, 659.25, 0.40, 0.16, BELL, 0.45),
                            (0.20, 783.99, 0.45, 0.18, BELL, 0.55), (0.30, 1046.5, 0.55, 0.22, BELL, 0.65)], 0.8)
save("answer_wrong", 0.70, [(0.00, 233.08, 0.30, 0.14, WOOD, 0.45), (0.24, 164.81, 0.46, 0.20, WOOD, 0.55)], 0.8)
save("answer_again", 0.42, [(0.00, 392.00, 0.16, 0.07, WOOD, 0.45), (0.17, 392.00, 0.25, 0.09, WOOD, 0.55)], 0.7)
