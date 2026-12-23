// Independent plant model for the review of firmware base-3.0.6. Written from base/spec/D51.md and firmware/base/WIRING.md, not from
// firmware/base/test/sim.h. 1 ms steps, one motor, one shaft angle, everything else follows from it.
#pragma once
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string>
#include <vector>
#include "base_logic.h"

struct Plant {
  // ---- what is built
  double n0 = 16.364 * 6;          // free speed of the main shaft, deg/s at 12.6 V
  double stallNm = 11.865, stallA = 12.0, freeA = 1.5, tauMs = 30, vbat = 12.4, rint = 0.05;
  double springs = 3;              // really fitted (0.25: rubber bands)
  double rubNm = 0;                // more friction in the assembled base
  double play = 36, collar = 29.33;
  double gHome = 13.5, gFull = 424.8, gRel = 431.9, gCycle = 553.8;
  double mmDeg = 0.567;
  double bump = 24, camOff = 17;
  bool swapped = false;            // the two motor wires are swapped
  double isScale = 1;              // the board's current output against the 12.5 A/V the program assumes
  int isMode = 0; double isVal = 0;   // 0 right, 1 reads zero, 2 a constant voltage
  // ---- contacts: 0 good, 1 stuck closed, 2 stuck open, 3 inverted. Order HOME, SEATED, INDEX
  int sw[3] = {0, 0, 0}; bool swapHS = false;
  double homeSticksTo = 0;         // the lever of SW_HOME lets go only at this gear angle (0: good)
  double bounce = 0;               // chance per ms that a contact reads wrong
  // ---- state
  double th = 0, om = 0; int lastDir = 1;   // main shaft
  double lead = 0;                 // shaft ahead of the launch sleeve, 0..play
  double g = 0;                    // big gear from its rest
  double col = 0;                  // collar travel, 0..collar (in)
  bool dartIn = true; double slackMm = 0;     // dart in the launcher: loose line behind it
  double lineM = 0, tautAt = -1, kLine = 300; // dart out: line out, tight below tautAt (N per m)
  double drum = 9;                 // m on the drum
  double I = 0, T = 0, peakT = 0, slackShot = 0;
  uint32_t t = 0; double homeAt = -1;   // the carriage is home again at this time after a shot
  int dir = 0, duty = 0; bool on = true;     // on: battery in
  int shots = 0, empty = 0; std::vector<uint32_t> shotT;
  uint32_t rn = 1;
  double rnd() { rn = rn * 1103515245u + 12345u; return ((rn >> 8) & 0xffff) / 65536.0; }

  double rP() const { double q = drum < 0 ? 0 : drum > 9 ? 9 : drum; return sqrt(400 + (729 - 400) * q / 9); }   // mm
  double amPerNm() const { return (stallA - freeA) / stallNm; }
  double lineT() const {
    if (dartIn) return slackMm < 0 ? -slackMm * 4 : 0;       // N: the line straight in the launcher is stiff
    if (tautAt >= 0 && lineM < tautAt) return (tautAt - lineM) * kLine;
    return 0;
  }
  double springNm() const {
    if (g < gHome * 0.5 || g > gRel) return 0;
    if (g > gFull) return 0.4;
    return 4.6 * springs / 3 * (29.9 + 90.4 * g / gFull) / 120.3;
  }
  void step1() {
    int d = dir * (swapped ? -1 : 1);
    double load = rubNm;
    bool fw = d ? d > 0 : lastDir > 0;
    if (fw) { if (lead >= play - 1e-9) load += springNm(); }
    else { if (col >= collar - 1e-9) load += (T = lineT()) > 0 ? (T + 1.5) / (16.6 * 27 / rP()) / amPerNm() : 0.05; }
    double u = d && on ? duty / 255.0 * (vbat - rint * I) / 12.6 : 0;
    if (d && ((d > 0) != (lastDir > 0)) && om < 1) { lastDir = d; om = 0; }
    if (d && ((d > 0) != (lastDir > 0))) u = -u;             // plugged: it brakes
    double tq = stallNm * (u - om / n0);
    om += (tq - load) / stallNm * n0 / tauMs; if (om < 0) om = 0;
    I = u > 0 ? fmax(0, stallA - freeA) * fmax(0, u - om / n0) + freeA * fmin(1, u * 4) : 0;
    double dt = om * 0.001;
    th += lastDir * dt;
    if (lastDir > 0) {
      double p = fmin(dt, play - lead); lead += p; col = fmax(0, col - dt); double drive = dt - p;
      if (col < collar - 2) {                                // the drum is free: a tight line pulls off what it needs
        if (dartIn && slackMm < 0) { drum += slackMm / 1000; slackMm = 0; }
        if (!dartIn && tautAt >= 0 && lineM < tautAt) { drum -= tautAt - lineM; lineM = tautAt; }
      }
      if (drive > 0) {
        double g0 = g; g += drive;
        if (dartIn) slackMm += mmDeg * fmax(0, fmin(g, gFull) - fmin(g0, gFull));
        if (g0 < gRel && g >= gRel) {
          shots++; shotT.push_back(t); if (!dartIn) empty++;
          slackShot = slackMm; homeAt = t + 45;
          if (dartIn) { dartIn = false; lineM = 4; drum = 5; tautAt = -1; }
        }
        if (g >= gCycle) g -= gCycle;
      }
    } else {
      lead = fmax(0, lead - dt); double p = fmin(dt, collar - col); col += p; double w = (dt - p) * 1.5 * M_PI / 180 * rP();
      if (w > 0) { if (dartIn) slackMm -= w; else lineM -= w / 1000; drum += w / 1000; }
    }
    T = lineT(); if (T > peakT) peakT = T;
    t++;
  }
  bool home() const {
    if (g > gRel) return homeAt < 0 || t >= homeAt;
    if (g < gHome) return true;
    return homeSticksTo > 0 && g < homeSticksTo;
  }
  uint16_t contacts() {
    bool c[3]; c[0] = home(); c[1] = dartIn && (g < gHome || g > gRel); double m = fmod(th - camOff, 60); if (m < 0) m += 60; c[2] = m < bump;
    if (swapHS) { bool x = c[0]; c[0] = c[1]; c[1] = x; }
    uint16_t b = 0;
    for (int i = 0; i < 3; i++) {
      if (sw[i] == 1) c[i] = true;
      if (sw[i] == 2) c[i] = false;
      if (sw[i] == 3) c[i] = !c[i];
      if (bounce > 0 && rnd() < bounce) c[i] = !c[i];
      if (c[i]) b |= 1 << i;
    }
    return b;
  }
  float isV() const { if (isMode == 1) return 0; if (isMode == 2) return (float)isVal; return dir && on ? (float)(I * isScale / 12.5 * duty / 255) : 0; }
};

static Plant P;
struct Host {                      // the board and the person at the keyboard
  gb::Base* b = nullptr; std::vector<std::string> ev; gb::Saved nvs; bool has = false; bool print = false; int lost = 0;
  uint32_t base = 0;               // offset of the board's clock against the plant's
  uint32_t ms() const { return P.t + base; }
};
static Host H;
static void ioW(int d, int u) { P.dir = u ? d : 0; P.duty = u; }
static float ioI() { return P.isV(); }
static float ioV() { return P.on ? (float)(P.vbat - P.rint * P.I) : 0; }
static uint16_t ioS() { return P.contacts(); }
static void ioSave(const gb::Saved& s) { H.nvs = s; H.has = true; }
static void ioOut(const char* l) { H.ev.push_back(l); if (H.print) printf("  %8.2f s  g %5.1f  %s\n", P.t / 1000.0, P.g, l); }
static uint32_t ioR() { return P.rn * 2654435761u; }
static void boot(bool keep = true) {
  gb::Io io; io.wiper = ioW; io.wiperIsVolts = ioI; io.vbat = ioV; io.switches = ioS; io.save = ioSave; io.out = ioOut; io.rand32 = ioR;
  gb::Base* o = H.b; H.b = new gb::Base; H.b->io = io;
  if (o && keep) { H.b->c = o->c; H.b->w.c = o->w.c; H.b->c.requireSeated = true; H.b->c.hostTimeoutS = 0; }   // bench settings stay in flash, these two do not
  delete o; ioW(0, 0);
  H.b->begin(H.ms()); H.b->restore(H.has ? &H.nvs : nullptr);
}
static void fresh() { P = Plant(); delete H.b; bool p = H.print; H = Host(); H.print = p; }
static void run(uint32_t ms) { for (uint32_t i = 0; i < ms; i++) { P.step1(); if (P.t % 5 == 0) H.b->tick(H.ms()); } }
static std::string cmd(const std::string& j) {
  char r[300]; H.b->handleLine(j.c_str(), (int)j.size(), r, sizeof r); if (H.print) printf("  %8.2f s  g %5.1f  -> %s\n%31s<- %s\n", P.t / 1000.0, P.g, j.c_str(), "", r); return r;
}
static bool ok(const std::string& r) { return r.find("\"ok\":true") != std::string::npos; }
static bool idle() { return !H.b->moving(); }
static uint32_t wait(uint32_t max) { uint32_t t0 = P.t; run(10); while (!idle() && P.t - t0 < max) run(5); run(400); return P.t - t0; }
static std::string armFire() {
  std::string r = cmd("{\"id\":1,\"cmd\":\"arm\"}"); size_t k = r.find("\"token\":"); if (k == std::string::npos) return r;
  run(50); return cmd("{\"id\":2,\"cmd\":\"fire\",\"token\":" + r.substr(k + 8, 6) + "}");
}
static std::string why() { return H.b->fault ? H.b->faultWhy : "-"; }
