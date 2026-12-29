"""Grains (discrete elements) with LAMMPS, package GRANULAR. Common part: contact law, sand, tools made of small balls.
Contact: Hertz with the grain's softened stiffness, Mindlin friction (mu), rolling resistance (sds, mur, stands for the edgy shape of real grains), stickiness = a constant pull at every contact
(DMT), given as k = pull / diameter^2 (Pa), so that finer grains give the same soil."""
import os, math, sys, numpy as np
G = 9.81; RHO = 2650.0
class Sim:
    twist = True; KR = float(os.environ.get("KR", 5))          # KR: stiffness of the rolling spring
    def __init__(s, d, mu, mur, k=0.0, E=2e7, nu=0.25, cor=0.3, mut=None, spread=0.2, bound="f f f", log="none", dtf=0.18, seed=1, types=2):
        from lammps import lammps
        s.l = lammps(cmdargs=["-log", log, "-screen", "none"]); s.c = s.l.command; s.d, s.mu, s.mur, s.k, s.E, s.nu, s.cor, s.spread, s.seed, s.types = d, mu, mur, k, E, nu, cor, spread, seed, types; s.mut = mu if mut is None else mut
        g = E / (2 * (1 + nu)); s.dt = dtf * math.pi * d * (1 - spread) / 2 * math.sqrt(RHO / g) / (0.163 * nu + 0.877)          # a share of the Rayleigh time of the smallest grain
        for q in ("units si", "atom_style sphere", f"boundary {bound}", "newton off", "comm_modify vel yes"): s.c(q)
    def law(s, mu, mur, k):
        m = s.d ** 3 * math.pi / 6 * RHO; kr = s.KR * s.E * s.d / 60; gr = 0.25 * math.sqrt(m * kr); gam = k * s.d / math.pi
        n = f"dmt {s.E} {1 * math.sqrt(s.E / RHO) / s.d ** 2} {s.nu} {gam}" if k > 0 else f"hertz/material {s.E} {s.cor} {s.nu}"
        return f"{n} tangential mindlin NULL 1.0 {mu} rolling sds {kr} {gr} {mur} {"twisting marshall " if s.twist else ""}damping {os.environ.get("DAMP", "viscoelastic") if k > 0 else "coeff_restitution"}"
    def pair(s, mu=None, mur=None, k=None):
        mu = s.mu if mu is None else mu; mur = s.mur if mur is None else mur; k = s.k if k is None else k
        s.c("pair_style granular"); s.c("pair_coeff * * " + s.law(mu, mur, k))
        if s.types > 1: s.c(f"pair_coeff 1 2 " + s.law(s.mut if mu == s.mu else mu, mur, 0.0)); s.c("pair_coeff 2 2 " + s.law(0.0, 0.0, 0.0))
    def x(s, name): return s.l.extract_variable(name)
    def fill(s, region, n, lo=1.0):
        """n loose grains at random places without touching; sizes evenly from (1 - spread) d to (1 + spread) d"""
        k = 9
        for j in range(k):
            dj = s.d * (1 + s.spread * (2 * (j + 0.5) / k - 1)); s.c(f"create_atoms 1 random {max(n // k, 1)} {s.seed * 100 + j + 7} {region} overlap {s.d * lo} maxtry 400"); s.c("group _new subtract all " + (" ".join(["_old"]) if j else "_none")) if False else None
        s.c(f"variable dia atom {s.d}*(1+{s.spread}*(2*random(0,1,{s.seed * 31 + 5})-1))"); s.c("set type 1 diameter v_dia"); s.c(f"set type 1 density {RHO}")
