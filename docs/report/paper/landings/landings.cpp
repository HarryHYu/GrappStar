// Thousands of simulated landings of the thrown dart. Physics: MuJoCo. Brain: the dart's REAL program (firmware/dart/kedge_dart/kedge_logic.h, unchanged, compiled in).
//   ./landings MODELS VARIANT CLASS FROM TO [brake=N,s] [dt=..] [trace=SEED] > out.csv        one line per landing; everything random hangs on CLASS and the number, so variants meet the same throws
// Classes: 0 flat, 1 bumps 1 to 5 cm, 2 smooth slope 5 to 25 deg, 3 loose stones on flat ground, 4 slope 0 to 25 with bumps and stones
// The worm motors of leg and arms are the ones of kedge/sim_righting/ground_check/ground_sim.mjs (class Hinge). Frame: z at right angles to the mean ground, x the way it is thrown; a slope is gravity leaning over.
#include <mujoco/mujoco.h>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <memory>
#include <string>
#include <vector>
#include "kedge_logic.h"
using namespace kedge; using std::max; using std::min;
static const double PI = M_PI, DEG = PI / 180, G = 9.81;
static float gMa = 0, gV = 7.4f; static int gDir[4], gDuty[4];
struct Rng { uint32_t a; explicit Rng(uint32_t s) : a(s * 7919u + 13u) {} double u() { a += 0x6D2B79F5u; uint32_t t = (a ^ (a >> 15)) * (1 | a); t = (t + (t ^ (t >> 7)) * (61 | t)) ^ t; return (t ^ (t >> 14)) / 4294967296.0; }
  double in(double p, double q) { return p + (q - p) * u(); } double n() { return sqrt(-2 * log(1 - u())) * cos(2 * PI * u()); } };
struct Worm {   // self-locking worm with play and two hard stops
  double max_, speed, stall, Ip, kG = 10, kS, cG, cS, phi, phiDot = 0, tauG = 0, ma = 0, bl = 1.5 * DEG; int dir = 0;
  Worm(double m, double sp, double st, double I, double ks) : max_(m), speed(sp), stall(st), Ip(I), kS(ks * 10) { cG = 0.3 * sqrt(kG * Ip); cS = 0.4 * sqrt(kS * Ip); phi = -bl - 0.013; }
  double torque(double dt, double Vb, double th, double om) {
    phiDot = 0; ma = 0;
    if (dir) { double load = max(0.0, dir * tauG), f = 1 - load / stall; if (f > 0) { phiDot = dir * speed * Vb / 8 * f; phi += phiDot * dt; } ma = 25 + (22.5 * Vb - 25) * min(1.0, load / stall); }
    double d = phi - th, dz = d > bl ? d - bl : d < -bl ? d + bl : 0, tg = 0, ts = 0, aG = 1 + (cG * dt + kG * dt * dt) / Ip, aS = 1 + (cS * dt + kS * dt * dt) / Ip;
    if (dz != 0) { tg = (kG * dz + (cG + kG * dt) * (phiDot - om)) / aG; if (tg * dz < 0) tg = 0; }
    if (th > max_) ts = min(0.0, (-kS * (th - max_) - (cS + kS * dt) * om) / aS); else if (th < 0) ts = max(0.0, (-kS * th - (cS + kS * dt) * om) / aS);
    tauG = tg; return tg + ts; } };

struct Throw { double v0, rise, wind, wdir, wp, wq, wr, dy, dp, T, mu, roll, tc, dr, slope, phi, A, L, errT; uint32_t gs; };
static Throw draw(int cls, int k) {
  Rng r(100000u * (cls + 1) + k); Throw t; t.v0 = r.in(5, 7); t.rise = 34; t.wind = r.in(0, 6); t.wdir = r.in(0, 2 * PI); t.wp = r.in(-6, 6); t.wq = 0.7 * r.n(); t.wr = 0.7 * r.n(); t.dy = 2 * DEG * r.n(); t.dp = 2 * DEG * r.n();
  t.T = r.in(0.25, 1.5); t.mu = r.in(0.4, 0.8); t.roll = r.in(0.0002, 0.002); t.tc = r.in(0.004, 0.015); t.dr = r.in(0.5, 1); double s = r.in(cls == 4 ? 0 : 5, 25); t.slope = cls == 2 || cls == 4 ? s : 0; t.phi = r.in(0, 2 * PI);
  double a = r.in(0.01, 0.05), l = r.u(); t.A = cls == 1 || cls == 4 ? a : 0; double lo = max(0.08, a / 0.35); t.L = lo + (0.4 - lo) * l; t.errT = 0.03 * r.n(); t.gs = (uint32_t)(r.u() * 1e9); return t; }

int main(int argc, char** argv) {
  std::string dir = argv[1], var = argv[2]; int cls = atoi(argv[3]), from = atoi(argv[4]), to = atoi(argv[5]); double brakeN = 0, brakeS = 0, dt0 = 0.0005, dt1 = 0.001, dt2 = 0.001; int trace = -1; double fmu = 1, fe = 1; const char* dump = nullptr; bool laid = false; double fixSlope = -1;
  for (int i = 6; i < argc; i++) { sscanf(argv[i], "brake=%lf,%lf", &brakeN, &brakeS); sscanf(argv[i], "dt=%lf,%lf,%lf", &dt0, &dt1, &dt2); sscanf(argv[i], "trace=%d", &trace); sscanf(argv[i], "friction=%lf", &fmu); sscanf(argv[i], "bounce=%lf", &fe); if (!strncmp(argv[i], "pose=", 5)) dump = argv[i] + 5; sscanf(argv[i], "laid=%lf", &fixSlope); } laid = fixSlope >= 0;
  bool rough = cls == 1 || cls == 4, stones = cls == 3 || cls == 4; char err[500]; std::string f = dir + "/" + var + "_" + (rough ? "1" : "0") + (stones ? "1" : "0") + ".xml";
  mjModel* m = mj_loadXML(f.c_str(), nullptr, err, 500); if (!m) { fprintf(stderr, "%s\n", err); return 1; } mjData* d = mj_makeData(m);
  auto id = [&](int t, const char* n) { return mj_name2id(m, t, n); }; int hull = id(mjOBJ_BODY, "hull"), pods = id(mjOBJ_BODY, "pods"), leg = id(mjOBJ_BODY, "leg"), r0 = id(mjOBJ_BODY, "r0"), gG = id(mjOBJ_GEOM, "ground"), jP = id(mjOBJ_JOINT, "pods"), jL = id(mjOBJ_JOINT, "leg");
  int qh = m->jnt_qposadr[m->body_jntadr[hull]], vh = m->jnt_dofadr[m->body_jntadr[hull]], qP = m->jnt_qposadr[jP], vP = m->jnt_dofadr[jP], qL = m->jnt_qposadr[jL], vL = m->jnt_dofadr[jL], NR = 0; while (id(mjOBJ_BODY, ("r" + std::to_string(NR)).c_str()) >= 0) NR++;
  int NS = 0; while (id(mjOBJ_BODY, ("s" + std::to_string(NS)).c_str()) >= 0) NS++; const double PIV[3] = {0.032645, 0, 0.011}, TIPX = 0.10263, TIPY = 0.023, DEP = 49.75 * DEG, MASS = 0.2561, legI = 5.2e-5; double T74 = 0.21, Vb = 7.4, stall = T74;
  mjtByte ggroup[6] = {0, 1, 0, 0, 0, 0}; if (from == 0) printf("n,cls,v0,wind,brake,mu,slope,phi,A,L,first,vhit,angle,rest,restTilt,slide,time1,result,fault,moves,leg,arms,secs,tilt,tipL,tipR,turnsRest,turnsEnd,caught,moved,legT,simS\n");
  double D0 = dt0, D1 = dt1, D2 = dt2; int again = 0; for (int k = from; k < to; k++) {
    if (again) { dt0 = D0 / 4; dt1 = D1 / 4; dt2 = D2 / 4; } else { dt0 = D0; dt1 = D1; dt2 = D2; }   // a run whose numbers blew up is done once more in steps a quarter as long
    Throw t = draw(cls, k); t.mu *= fmu; if (fe != 1 && t.dr < 0.999) { double e = fe * exp(-PI * t.dr / sqrt(1 - t.dr * t.dr)), l = -log(max(e, 1e-9)); t.dr = l / sqrt(PI * PI + l * l); } int stoneLeg = 0, stoneArm = 0; if (laid) t.slope = fixSlope; Rng r(t.gs); double sl = t.slope * DEG, up[3] = {sin(sl) * cos(t.phi), sin(sl) * sin(t.phi), cos(sl)}; mj_resetData(m, d); m->opt.timestep = dt0; for (int i = 0; i < 3; i++) m->opt.gravity[i] = -G * up[i];
    m->geom_friction[3 * gG] = t.mu; m->geom_friction[3 * gG + 1] = 0.002; m->geom_friction[3 * gG + 2] = t.roll; m->geom_solref[2 * gG] = t.tc; m->geom_solref[2 * gG + 1] = t.dr; for (int g = 0; g < m->ngeom; g++) if (m->geom_contype[g] == 2) { m->geom_friction[3 * g] = 0.01; }
    double th0 = t.rise * DEG, vx = t.v0 * cos(th0), vz = t.v0 * sin(th0), W[3] = {t.wind * cos(t.wdir), t.wind * sin(t.wdir), 0};
    // where and when it will about come down (a point with drag and rope): the rough ground is laid there, and the short brake is timed with it
    double X = 0, Y = 0, Z = 0.55, vy = 0, tt = 0, a = vx, b = vz; while (Z > 0.03 && tt < 3) { double h = 0.001, ux = a - W[0], uy = vy - W[1], uz = b, s = sqrt(ux * ux + uy * uy + uz * uz), c = 0.5 * 1.2 * 2.6e-3 * s / MASS, q = t.T / MASS / max(0.1, sqrt(a * a + vy * vy + b * b)); double cy = 0.5 * 1.2 * 0.78 * 0.042 * 0.16 * fabs(uy) / MASS;
      a += h * (-c * ux - q * a - G * up[0]); vy += h * (-cy * uy - q * vy - G * up[1]); b += h * (-c * uz - q * b - G * up[2]); X += a * h; Y += vy * h; Z += b * h; tt += h; } if (laid) X = Y = 0;
    double S0[2] = {-(X + 0.35), -Y}; if (laid) S0[0] = S0[1] = 0;      // the ground patch stays round the origin, the rover stands at S0
    if (rough) { int nr = m->hfield_nrow[0], nc = m->hfield_ncol[0]; float* H = m->hfield_data; double sx = m->hfield_size[0], sy = m->hfield_size[1], w[48][3]; for (auto& q : w) { double an = r.in(0, 2 * PI), kk = 2 * PI / (t.L * r.in(0.7, 1.5)); q[0] = kk * cos(an); q[1] = kk * sin(an); q[2] = r.in(0, 2 * PI); }
      double s = t.A / 2 / sqrt(48.0), Hz = m->hfield_size[2]; for (int i = 0; i < nr; i++) for (int j = 0; j < nc; j++) { double x = (2.0 * j / (nc - 1) - 1) * sx, y = (2.0 * i / (nr - 1) - 1) * sy, h = 0; for (auto& q : w) h += cos(q[0] * x + q[1] * y + q[2]); H[i * nc + j] = (float)min(1.0, max(0.0, 0.5 + h * s / Hz)); }
      }
    auto groundZ = [&](double x, double y) { double p[3] = {x, y, 1.0}, v[3] = {0, 0, -1}, nn[3]; int g; double q = mj_ray(m, d, p, v, ggroup, 1, -1, &g, nn); return q < 0 ? -0.2 : 1.0 - q; };
    for (int i = 0; i < NS; i++) { int g = id(mjOBJ_GEOM, ("s" + std::to_string(i)).c_str()), bd = m->geom_bodyid[g], qa = m->jnt_qposadr[m->body_jntadr[bd]]; double an = r.in(0, PI);
      d->qpos[qa] = -0.25 + r.in(-0.45, 0.45); d->qpos[qa + 1] = r.in(-0.3, 0.3); d->qpos[qa + 2] = 5 + i; d->qpos[qa + 3] = cos(an / 2); d->qpos[qa + 4] = d->qpos[qa + 5] = 0; d->qpos[qa + 6] = sin(an / 2); }
    d->qpos[qh] = 0; d->qpos[qh + 1] = 3; d->qpos[qh + 2] = 2; mj_forward(m, d); for (int i = 0; i < NS; i++) { int g = id(mjOBJ_GEOM, ("s" + std::to_string(i)).c_str()), qa = m->jnt_qposadr[m->body_jntadr[m->geom_bodyid[g]]]; d->qpos[qa + 2] = groundZ(d->qpos[qa], d->qpos[qa + 1]) + m->geom_size[3 * g + 2] + 0.001; }
    // the throw: nose up 34 deg, a little crooked, spinning; belly down on the rail
    double qy[4], qp[4], ay[3] = {0, 0, 1}, ap[3] = {0, 1, 0}, q0[4]; mju_axisAngle2Quat(qy, ay, t.dy); mju_axisAngle2Quat(qp, ap, -th0 + t.dp); mju_mulQuat(q0, qy, qp);
    if (laid) { double qr[4], ax[3] = {1, 0, 0}; mju_axisAngle2Quat(qr, ax, r.in(-PI, PI)); mju_copy4(q0, qr); d->qpos[qh + 2] = 0.04; d->qpos[qh] = d->qpos[qh + 1] = 0; } else { d->qpos[qh] = S0[0]; d->qpos[qh + 1] = S0[1]; d->qpos[qh + 2] = 0.55; d->qvel[vh] = vx; d->qvel[vh + 1] = 0; d->qvel[vh + 2] = vz; d->qvel[vh + 3] = t.wp; d->qvel[vh + 4] = t.wq; d->qvel[vh + 5] = t.wr; }
    mju_copy4(d->qpos + qh + 3, q0); mj_forward(m, d);
    auto K = std::make_unique<Kedge>(); K->io.setMotor = [](int a, int b, int c) { gDir[a] = b; gDuty[a] = c; }; K->io.current_mA = [] { return gMa; }; K->io.rail_V = [] { return gV; }; K->io.log = [](const char*) {}; K->io.setVideo = nullptr; memset(gDir, 0, sizeof gDir); memset(gDuty, 0, sizeof gDuty); K->imuOk = true; gV = (float)Vb;
    Worm wp(DEP, 49.75 / 1.55 * DEG, stall, 7e-5, 4), wl(178 * DEG, 178 / 3.8 * DEG, stall, legI, 2);
    double T = 0, touch = -1, vhit = 0, ang = 0, still = 0, L0 = 0, slack = t.T < 0.5 ? 1.79 - (t.T - 0.25) / 0.25 * 0.98 : t.T < 1 ? 0.81 - (t.T - 0.5) / 0.5 * 0.54 : 0.27 - (t.T - 1) / 0.5 * 0.17, vPrev[3] = {0}, tRest = -1, pRest[3] = {0}, pHit[3] = {0}, slide = 0, restTilt = 0, turnsRest = 0, legT = 0; bool havePrev = false, autoOn = false; const char *first = "none", *rest = "none", *res = "time"; int seq = 0, nLeg = 0, nArm = 0, n = 0, t0 = 1000;
    double tb = brakeN > 0 && !laid ? tt - brakeS + t.errT : 1e9;
    auto rel = [&](const double* p, double* o) { double v[3]; mju_sub3(v, p, d->xpos + 3 * hull); mju_mulMatTVec3(o, d->xmat + 9 * hull, v); };
    auto turns = [&] {   // how often the rope goes round the long axis of the dart, beside its body
      double s = 0, pa = 0; bool on = false; for (int i = 1; i < NR; i++) { int bd = r0 + i; double o[3]; rel(d->xpos + 3 * bd, o); double rr = hypot(o[1], o[2]); if (o[0] < 0.085 && o[0] > -0.080 && rr < 0.07) { double q = atan2(o[2], o[1]); if (on) { double e = q - pa; while (e > PI) e -= 2 * PI; while (e < -PI) e += 2 * PI; s += e; } pa = q; on = true; } else on = false; } return fabs(s) / (2 * PI); };
    auto tiltN = [&] {   // the dart's top against the ground under it (a plane through the heights under the body)
      double n3[3] = {0, 0, 1}; if (rough) { double Sx = 0, Sy = 0, Sz = 0, P[21][3]; int c = 0; for (int i = 0; i < 7; i++) for (int j = -1; j < 2; j++) { double q[3] = {-0.07 + 0.023 * i, 0.018 * j, 0}, o[3]; mju_mulMatVec3(o, d->xmat + 9 * hull, q); o[0] += d->xpos[3 * hull]; o[1] += d->xpos[3 * hull + 1]; o[2] = groundZ(o[0], o[1]); mju_copy3(P[c++], o); Sx += o[0]; Sy += o[1]; Sz += o[2]; }
        double A = 0, B = 0, C = 0, D = 0, E = 0; for (auto& p : P) { double x = p[0] - Sx / c, y = p[1] - Sy / c, z = p[2] - Sz / c; A += x * x; B += x * y; C += y * y; D += x * z; E += y * z; } double dt = A * C - B * B; if (dt > 1e-12) { n3[0] = -(D * C - E * B) / dt; n3[1] = -(E * A - D * B) / dt; mju_normalize3(n3); } }
      const double* R = d->xmat + 9 * hull; return acos(max(-1.0, min(1.0, R[2] * n3[0] + R[5] * n3[1] + R[8] * n3[2]))) / DEG; };
    double tip[2] = {99, 99}, endTilt = 0; bool caught = false, over = false;
    while (!over) {
      const double* R = d->xmat + 9 * hull; double vL6[6]; mj_objectVelocity(m, d, mjOBJ_BODY, hull, vL6, 1); double* vb = vL6 + 3; if (touch >= 0 && !autoOn && T > touch + 0.3 && n % 10 == 0) m->opt.timestep = dt1; double dt = m->opt.timestep; mju_zero(d->qfrc_applied, m->nv); mju_zero(d->xfrc_applied, 6 * m->nbody); double* X6 = d->xfrc_applied + 6 * hull;
      if (touch < 0 || T < touch + 1) {   // air: cross flow on 8 slices, drag along the axis, the turning force at the nose (as kedge/flight_sim.py)
        double wb[3]; mju_mulMatTVec3(wb, R, W); double F[3] = {0}, M[3] = {0}, U = vb[0] - wb[0]; F[0] = -0.5 * 1.2 * 2.6e-3 * fabs(U) * U;
        auto put = [&](double x, double fy, double fz) { F[1] += fy; F[2] += fz; M[1] -= x * fz; M[2] += x * fy; };
        for (int i = 0; i < 8; i++) { double x = 0.0726 - 0.02 * i, uy = vb[1] - wb[1] + vL6[2] * x, uz = vb[2] - wb[2] - vL6[1] * x, s = 0.5 * 1.2 * 1.2 * 0.65 * 0.042 * 0.02 * hypot(uy, uz); put(x, -s * uy, -s * uz); if (!i && U > 0) put(x, -1.2 * U * 1.39e-3 * uy, -1.2 * U * 1.39e-3 * uz); }
        double Fw[3], Mw[3], c[3]; mju_mulMatVec3(Fw, R, F); mju_mulMatVec3(Mw, R, M); mju_sub3(c, d->xpos + 3 * hull, d->xipos + 3 * hull); double e[3]; mju_cross(e, c, Fw); for (int i = 0; i < 3; i++) { X6[i] += Fw[i]; X6[3 + i] += Mw[i] + e[i]; } }
      int e = r0 + NR - 1; double pe[3], to3[3]; mju_copy3(pe, d->xipos + 3 * e); pe[0] -= S0[0]; pe[1] -= S0[1]; to3[0] = -pe[0]; to3[1] = -pe[1]; to3[2] = 0.55 - pe[2]; double dist = sqrt(pe[0] * pe[0] + pe[1] * pe[1] + to3[2] * to3[2]), Tn = 0;
      if (laid) { to3[0] -= 3; dist = mju_norm3(to3); Tn = 0; } else if (touch < 0) { Tn = T >= tb ? max(brakeN, t.T) : t.T; if (pe[0] < 0.05) { double vw[3]; mju_copy3(vw, d->qvel + vh); mju_scl3(to3, vw, -1); } L0 = dist; } else { if (L0 < 50 && T - touch < dt * 1.5) { L0 += slack; } if (dist > L0) { Tn = t.T; L0 = dist; } if (T >= tb && T < tb + brakeS) { Tn = brakeN; } }
      if (Tn > 0) { mju_normalize3(to3); for (int i = 0; i < 3; i++) d->xfrc_applied[6 * e + i] += Tn * to3[i]; }
      d->qfrc_applied[vP] = wp.torque(dt, Vb, d->qpos[qP], d->qvel[vP]); d->qfrc_applied[vL] = wl.torque(dt, Vb, d->qpos[qL], d->qvel[vL]); if (seq == RT_LEG_OUT && wl.dir > 0) legT = max(legT, min(wl.tauG, stall));
      if (n % (int)lround(0.005 / dt) == 0) {   // the program, every 5 ms: acceleration at its sensor, motor current, battery
        double p[3] = {-0.0589, 0, 0.004}, v[3], w[3], c[3], ac[3] = {0}, ff[3], o[3]; mju_cross(c, vL6, p); mju_add3(w, vb, c); mju_mulMatVec3(v, R, w); if (havePrev) { mju_sub3(ac, v, vPrev); mju_scl3(ac, ac, 200); } mju_copy3(vPrev, v); havePrev = true; for (int i = 0; i < 3; i++) o[i] = ac[i] + G * up[i]; mju_mulMatTVec3(ff, R, o);
        float q[4] = {1, 0, 0, 0}, A[3]; for (int i = 0; i < 3; i++) A[i] = (float)(ff[i] + 0.03 * (r.u() - 0.5)); double g = mju_norm3(ff) / G; uint32_t now = t0 + (uint32_t)lround(T * 1000); gMa = (float)(wp.ma + wl.ma);
        if (touch >= 0 || laid) { K->imuSample(now, q, A); K->tick(now); }
        if (!autoOn && touch >= 0) { still = g > 0.85 && g < 1.15 ? still + 0.005 : 0; if (still > 1 || T > touch + 8) { autoOn = true; tRest = T; mju_copy3(pRest, d->xpos + 3 * hull); slide = hypot(pRest[0] - pHit[0], pRest[1] - pHit[1]); restTilt = tiltN(); rest = restTilt < 45 ? "belly" : restTilt < 110 ? "side" : "back"; if (fabs(R[6]) > 0.7) rest = "upended"; turnsRest = turns(); m->opt.timestep = dt2; K->startAuto(now); n = -1; } }
        else if (autoOn) { int s = K->seq; if (s != seq) { if (s == RT_LEG_OUT) nLeg++; if (s == RT_PODS) nArm++; seq = s; }
          double mv = hypot(d->xpos[3 * hull] - pRest[0], d->xpos[3 * hull + 1] - pRest[1]); if (K->fault) { res = "gave up"; over = true; } else if (s == D_DEPLOY) { res = "upright"; over = true; } else if (mv > 1) { res = "slid away"; over = true; } else if (T > tRest + 200) over = true; }
        wp.dir = gDuty[DEPLOY] ? gDir[DEPLOY] : 0; wl.dir = gDuty[KICK] ? gDir[KICK] : 0; }
      if (rough && touch >= 0 && (fabs(d->xpos[3 * hull]) > 1.85 || fabs(d->xpos[3 * hull + 1]) > 1.1)) { res = "off the field"; over = true; }
      mj_step(m, d); T += dt; n++; if (d->warning[mjWARN_BADQACC].number || !std::isfinite(d->qpos[qh])) { res = "blow up"; over = true; break; }
      if (trace == k && n % 20 == 0) { fprintf(stderr, "%.3f", T); for (int i = 0; i < 7; i++) fprintf(stderr, " %.4f", d->qpos[qh + i]); fprintf(stderr, " %.3f %.3f %d", d->qpos[qP] / DEG, d->qpos[qL] / DEG, seq); for (int i = 0; i < NR; i++) fprintf(stderr, " %.4f %.4f %.4f", d->xpos[3 * (r0 + i)], d->xpos[3 * (r0 + i) + 1], d->xpos[3 * (r0 + i) + 2]); fprintf(stderr, "\n"); }
      if (dump && autoOn && n % 10 == 0) { bool a = false, b = false; for (int i = 0; i < d->ncon; i++) { int g = d->contact[i].geom[0], h = d->contact[i].geom[1]; if (m->geom_contype[h] == 4) std::swap(g, h); if (m->geom_contype[g] != 4) continue; int bd = m->geom_bodyid[h]; if (bd == leg && seq == RT_LEG_OUT) a = true; if (bd == pods) b = true; } stoneLeg += a; stoneArm += b; }
      if (touch < 0) for (int i = 0; i < d->ncon; i++) { int a = d->contact[i].geom[0], b = d->contact[i].geom[1]; if (m->geom_contype[a] == 2) std::swap(a, b); if (m->geom_contype[b] != 2 || !(m->geom_contype[a] == 1 || m->geom_contype[a] == 4)) continue; touch = T; vhit = mju_norm3(d->qvel + vh); mju_copy3(pHit, d->xpos + 3 * hull); ang = asin(max(-1.0, min(1.0, d->xmat[9 * hull + 6]))) / DEG; const char* q = mj_id2name(m, mjOBJ_GEOM, b); double o[3]; rel(d->contact[i].pos, o); first = o[0] > 0.055 ? "nose" : o[0] < -0.06 ? "tail" : "side"; (void)q; break; }
    }
    if (!strcmp(res, "blow up") && !again) { again = 1; k--; continue; } again = 0;
    endTilt = tiltN(); mj_forward(m, d); if (autoOn) for (int i = 0; i < 2; i++) { double p[3] = {PIV[0] - TIPX * cos(DEP), i ? -TIPY : TIPY, PIV[2] - TIPX * sin(DEP)}, o[3]; mju_mulMatVec3(o, d->xmat + 9 * hull, p); mju_addTo3(o, d->xpos + 3 * hull); tip[i] = (groundZ(o[0], o[1]) - o[2]) * 1000; }   // mm under the ground when the arms are all the way down
    double te = turns(); for (int i = 0; i < d->ncon; i++) { int a = d->contact[i].geom[0], b = d->contact[i].geom[1]; if (m->geom_contype[a] == 8) std::swap(a, b); if (m->geom_contype[b] == 8 && (m->geom_bodyid[a] == pods || m->geom_bodyid[a] == leg)) caught = true; }
    double mv = hypot(d->xpos[3 * hull] - pRest[0], d->xpos[3 * hull + 1] - pRest[1]);
    if (dump) { FILE* o = fopen((std::string(dump) + "_" + std::to_string(cls) + "_" + std::to_string(k) + ".txt").c_str(), "w"); fprintf(o, "%d %d %s\n", stoneLeg * 10, stoneArm * 10, res); for (int i = 0; i < m->nq; i++) fprintf(o, "%.6f ", d->qpos[i]); fprintf(o, "\n"); if (rough) for (int i = 0; i < m->nhfielddata; i++) fprintf(o, "%.5f ", m->hfield_data[i]); fprintf(o, "\n"); fclose(o); }   // ms the leg (while it pushes) and the arms touched a stone; the last pose
    printf("%d,%d,%.2f,%.1f,%.2f,%.2f,%.1f,%.0f,%.0f,%.0f,%s,%.2f,%.0f,%s,%.0f,%.3f,%.2f,%s,%d,%d,%d,%d,%.1f,%.0f,%.0f,%.0f,%.2f,%.2f,%d,%.3f,%.3f,%.1f\n", k, cls, t.v0, t.wind, t.T, t.mu, t.slope, t.phi / DEG, t.A * 1000, t.A > 0 ? t.L * 1000 : 0, first, vhit, ang, rest, restTilt, slide, tRest - touch, res, K->fault, K->rightN, nLeg, nArm, T - tRest, endTilt, tip[0], tip[1], turnsRest, te, (int)caught, autoOn ? mv : 0, legT, T); fflush(stdout);
  }
  return 0;
}
