"""Takes the dart's and the rover's WiFi password out of a clean copy. Only the copy is changed.

The old password is read out of the dart's program, so it does not stand here. When the project itself keeps it outside, nothing is left to do.
Dart: the password comes from wifi_secret.h beside the sketch. Jetson: from ~/.config/grappstar/wifi.
"""
import os
import re

HEADER = '''// The WiFi password is not in the project. It stands in wifi_secret.h beside this file.
#if __has_include("wifi_secret.h")
#include "wifi_secret.h"
#elif defined(KEDGE_PC_SIM)
#define KEDGE_WIFI_PASS "only-in-the-simulator"
#else
#error "No WiFi password. Copy wifi_secret.example.h, call the copy wifi_secret.h, and write your own password in it."
#endif
static_assert(sizeof(KEDGE_WIFI_PASS) - 1 >= 12 && sizeof(KEDGE_WIFI_PASS) - 1 <= 63, "The WiFi password in wifi_secret.h needs 12 to 63 letters and numbers.");
'''
EXAMPLE = '''// Copy this file, call the copy wifi_secret.h, and write your own password between the quotes: 12 to 63 letters and numbers.
#define KEDGE_WIFI_PASS "changeme"
'''
READ = '''# The WiFi passwords stand in a file in the home folder. Read as plain text, never run as a program.
SECRETS="${GRAPPSTAR_WIFI_FILE:-$HOME/.config/grappstar/wifi}"
read_pass() { [ -r "$SECRETS" ] && sed -n "s/^$1=//p" "$SECRETS" | head -n 1 || true; }
'''
SKETCH = "firmware/dart/kedge_dart/kedge_dart.ino"


def old_password(dest):
    if not os.path.exists(os.path.join(dest, SKETCH)):
        return None
    m = re.search(r'softAP\("[^"]*",\s*"([^"]+)"\)', open(os.path.join(dest, SKETCH), encoding="utf8").read())
    return m[1] if m else None


def apply(dest):
    pw = old_password(dest)
    if not pw:
        return 0
    done = set()

    def edit(f, pairs):
        p = os.path.join(dest, f); t = open(p, encoding="utf8").read()
        for old, new in pairs:
            if old not in t:
                raise SystemExit(f"STOP: {f} has changed, wifi_outside.py does not know it any more. Looked for: {old.splitlines()[0][:60].replace(pw, '...')}")
            t = t.replace(old, new)
        open(p, "w", encoding="utf8").write(t); done.add(f)

    edit(SKETCH, [('#include "kedge_logic.h"\n', '#include "kedge_logic.h"\n' + HEADER), (f'softAP("KEDGE", "{pw}")', 'softAP("KEDGE", KEDGE_WIFI_PASS)')])
    open(os.path.join(dest, os.path.dirname(SKETCH), "wifi_secret.example.h"), "w").write(EXAMPLE)
    edit("firmware/dart/sim/Makefile", [("-I../kedge_dart\n", "-I../kedge_dart -DKEDGE_PC_SIM\n")])
    edit("jetson/setup/field.sh", [
        (f'PASS="{pw}"\n', READ + 'PASS="$(read_pass KEDGE_PASS)"\n'),
        ('case "${1:-status}" in\nfield)\n', 'case "${1:-status}" in\nfield)\n    [[ ${#PASS} -ge 12 ]] || die "Write the line KEDGE_PASS=... (12 letters or more) into $SECRETS, the same word as in the dart\'s wifi_secret.h."\n'),
        ("ipv6.method ignore >/dev/null\n    fi\n", "ipv6.method ignore >/dev/null\n    else\n        nmcli connection modify \"$CON\" wifi-sec.psk \"$PASS\"\n    fi\n")])
    edit("jetson/setup/hotspot.sh", [(f'PASS="${{HOTSPOT_PASS:-{pw}}}"\n', READ + 'PASS="${HOTSPOT_PASS:-$(read_pass HOTSPOT_PASS)}"\n')])
    # the texts: only where the word follows "password", because the project has the same name
    near = re.compile(r"(?i)(passw(?:or)?d(?:\s*(?:is|:|=))?\s*)([*`\"']{0,2})" + re.escape(pw) + r"\2(?![\w-])")
    for d, _, fs in os.walk(dest):
        for n in fs:
            if n.endswith((".md", ".ino", ".html", ".py", ".sh", ".txt", ".h", ".js", ".json")):
                p = os.path.join(d, n); t = open(p, encoding="utf8", errors="surrogateescape").read()
                new = near.sub(lambda m: m[1] + ("YOUR_OWN" if re.search(r"(?i)nmcli|connect", t[max(0, m.start() - 60):m.start()]) else "(your own)"), t).replace(f'softAP("KEDGE", "{pw}")', 'softAP("KEDGE", KEDGE_WIFI_PASS)')
                if new != t:
                    open(p, "w", encoding="utf8", errors="surrogateescape").write(new); done.add(os.path.relpath(p, dest))
    return len(done)


def rule(pw):
    """What the check looks for afterwards: the old word beside the word password, anywhere, also in a PDF."""
    return ("WiFi password", re.compile(r"(?i)pass(?:word|wd)?\W{0,14}(?:is\W{0,4})?" + re.escape(pw) + r"(?![\w-])"))
