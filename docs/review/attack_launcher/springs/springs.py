#!/usr/bin/env python3
"""Two small sums for BOOK_3, all CALCULATED: the hang test of one spring, and the catching line inside it.   python3 springs.py
Spring as counted (base/spec/params.py SPRING, from the maker's list, never measured): 165 mm long, 16.0 outside, wire 1.37, 97 turns, 4.0 N to open it, then 0.114 N/mm.
In the launcher (MEASURED in the drawing): pins 188 mm apart with the sled at the front, 158 when it runs into the bumpers, 430 drawn."""
import math

L0, OD, WIRE, TURNS, F0, K = 165.1, 16.0, 1.37, 97, 4.0, 0.114
REST, BUMP, DRAWN, LINE = 188.0, 158.0, 430.0, 480.0


def pull(length, harder=1.0):
    return harder * (F0 + K * (length - L0))


def length(newton, harder=1.0):
    """how long one spring gets under a weight, when it is `harder` times as strong as counted"""
    return L0 + max(0.0, newton / harder - F0) / K


def harder_from(cm, kg=3.0):
    return kg * 9.81 / pull(10 * cm)


def turns_of_line(span):
    """the slack line as a loose screw against the inner wall: how many times round, or None when it can not fit in"""
    r = math.pi * (OD - 2 * WIRE - 1.0)
    pitch = r / math.sqrt((LINE / span) ** 2 - 1)
    return span / pitch


def gap(span):
    """mean gap between two turns"""
    return max(0.0, span - L0) / TURNS


def squeeze():
    """force of two turns on a 1 mm line between them, sled at the front"""
    return F0 + K * TURNS * 1.0 - pull(REST)


if __name__ == "__main__":
    print(f"drawn: {pull(DRAWN):.0f} N = {pull(DRAWN) / 9.81:.1f} kg on one spring")
    for kg in (2, 3):
        print(f"{kg} kg: " + ", ".join(f"{100 * (h - 1):+.0f} %: {length(kg * 9.81, h) / 10:.1f} cm" for h in (0.85, 0.9, 1, 1.1, 1.15, 1.5)))
    print("limits with 3 kg: " + ", ".join(f"{c} cm = {100 * (harder_from(c) - 1):+.0f} %" for c in (36, 42)))
    print(f"line {LINE:.0f} mm: slack {LINE - DRAWN:.0f} drawn, {LINE - REST:.0f} at rest, {LINE - BUMP:.0f} in the bumpers")
    print(f"it lies in the spring {turns_of_line(REST):.0f} times round at rest, {turns_of_line(DRAWN):.0f} times drawn")
    print(f"gap between turns: drawn {gap(DRAWN):.1f} mm, at rest {gap(REST):.2f} mm; the 1 mm line fits between while the spring is longer than {L0 + TURNS:.0f} mm")
    print(f"caught between two turns at rest it is squeezed with {squeeze():.0f} N (it breaks at 667)")
