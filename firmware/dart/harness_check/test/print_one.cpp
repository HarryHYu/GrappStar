// t FAULT... : what the check program prints. swap A B | off N | tie "X" "Y"
#include "pretend.h"
using namespace hc;
int main(int c, char** v) {
  bool bare = false, g = false; Dart d;
  for (int i = 1; i < c; i++) { std::string a = v[i];
    if (a == "swap") { int x = atoi(v[++i]), y = atoi(v[++i]); std::swap(d.B[x], d.B[y]); } else if (a == "off") d.gone[atoi(v[++i])] = true;
    else if (a == "tie") { std::string x = v[++i], y = v[++i]; d.bridge.push_back({x, y}); } else if (a == "move") { int x = atoi(v[++i]); d.B[x] = v[++i]; } else if (a == "bare") bare = true; else if (a == "g") g = true; }
  if (bare) for (int n = 1; n < 49; n++) d.gone[n] = true;
  for (int n : {1,2,3,4,5,6,7,8,12,39,40,41,42,43,44,45,46,47,48}) if (!getenv("SECOND")) d.gone[n] = true;
  d.build(); Check H(d); H.run(); if (g && H.ask) H.run(true);
  char t[300]; puts("==== THE DART'S WIRES ====   ON plug OUT, no bench battery");
  if (H.valid) for (int n = 1; n < 49; n++) if (H.say[n] != S_METER) { H.line(n, t, sizeof t); puts(t); }
  if (H.valid) { printf("meter      I cannot see these, use the list on the page:"); for (int n = 1; n < 49; n++) if (H.say[n] == S_METER) printf(" %d", n); puts(""); }
  for (int k = 0; k < H.nExtra; k++) printf(">>> %s\n", H.extra[k]);
  if (H.valid && !H.looks() && !H.stopped && H.ina && H.bno && !H.nExtra) puts("ALL THAT I CAN SEE IS GOOD. Now the meter list on the page, then the battery.");
  else printf("NO BATTERY YET. %d line(s) say LOOK HERE. USB out, repair the top one, test again.\n", H.looks());
}
