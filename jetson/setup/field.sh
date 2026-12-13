#!/usr/bin/env bash
# Switch the Jetson's built-in WiFi between the dart (field) and the home network.
#
#   bash setup/field.sh field    join the dart's WiFi KEDGE and print the address for the phone
#   bash setup/field.sh home     leave KEDGE and rejoin the home WiFi (keeps trying for about 3 min)
#   bash setup/field.sh status   which network the WiFi is on, and the phone address
#
# Field use (option A in README section 6): the Jetson and the phone both join KEDGE, the phone opens
# http://192.168.4.x:8080 . The dart must be powered first. KEDGE has no internet.
#
# The connection is called "grappstar-kedge". It never starts by itself (autoconnect off), so the Jetson does not
# jump to the dart at home when the dart is switched on; this script is the only thing that joins it.
# It never becomes the default route, so a cable or second network keeps the internet.
#
# The home network is the WiFi connection that was active when "field" ran (saved in ~/.grappstar_home_wifi);
# set HOME_WIFI=<name> to choose another. No sudo needed on a desktop login.
set -euo pipefail

CON="grappstar-kedge"
SSID="KEDGE"
PASS="grappstar"
DART="192.168.4.1"
PORT="${GRAPPSTAR_PORT:-8080}"
SAVE="$HOME/.grappstar_home_wifi"

die() { echo "$*" >&2; exit 1; }
command -v nmcli >/dev/null 2>&1 || die "nmcli not found. Install it with: sudo apt-get install network-manager"

wifi_dev() {
    # built-in WiFi first (not USB: a USB adapter may be running the option B hotspot)
    local d path
    for d in $(nmcli -t -f DEVICE,TYPE device | awk -F: '$2 == "wifi" { print $1 }'); do
        path="$(readlink -f "/sys/class/net/$d/device" 2>/dev/null || true)"
        [[ "$path" == */usb* ]] || { echo "$d"; return; }
    done
    nmcli -t -f DEVICE,TYPE device | awk -F: '$2 == "wifi" { print $1; exit }'
}

active_con() { nmcli -t -f NAME,DEVICE connection show --active | awk -F: -v d="$1" '$2 == d { print $1; exit }'; }

phone_url() {
    local ip
    ip="$(ip -4 -o addr show "$1" 2>/dev/null | awk '{ print $4 }' | cut -d/ -f1 | head -1)"
    if [[ -n "$ip" ]]; then echo "http://$ip:$PORT"; else echo "(no address yet)"; fi
}

DEV="$(wifi_dev)"
[[ -n "$DEV" ]] || die "No WiFi interface found (nmcli device)."

case "${1:-status}" in
field)
    cur="$(active_con "$DEV")"
    if [[ -n "$cur" && "$cur" != "$CON" ]]; then echo "$cur" > "$SAVE"; fi
    echo "Looking for the dart's WiFi $SSID (is the dart switched on?)"
    found=""
    for _ in 1 2 3 4 5 6; do
        if nmcli -t -f SSID device wifi list ifname "$DEV" --rescan yes 2>/dev/null | grep -qx "$SSID"; then found=1; break; fi
        sleep 3
    done
    [[ -n "$found" ]] || die "$SSID not found. Switch the dart on, wait 10 s, and run this again. Still on: ${cur:-nothing}"
    if ! nmcli -t -f NAME connection show | grep -qx "$CON"; then
        nmcli connection add type wifi ifname "$DEV" con-name "$CON" ssid "$SSID" \
            wifi-sec.key-mgmt wpa-psk wifi-sec.psk "$PASS" \
            connection.autoconnect no ipv4.never-default yes ipv6.method ignore >/dev/null
    fi
    echo "Joining $SSID (the Jetson leaves ${cur:-its current network}; no internet until 'home')"
    nmcli -w 30 connection up "$CON" ifname "$DEV" >/dev/null || die "Could not join $SSID. Try again closer to the dart."
    if ping -c 2 -W 1 "$DART" >/dev/null 2>&1; then echo "Dart answers at $DART"; else echo "WARNING: joined, but the dart at $DART does not answer ping"; fi
    echo
    echo "Phone: join WiFi $SSID (password $PASS), stay connected when it says no internet, then open"
    echo "    $(phone_url "$DEV")"
    echo "Back to home WiFi later: bash setup/field.sh home"
    ;;
home)
    home="${HOME_WIFI:-}"
    [[ -n "$home" || ! -f "$SAVE" ]] || home="$(cat "$SAVE")"
    [[ -n "$home" ]] || die "Home WiFi unknown. Run: HOME_WIFI=<name> bash setup/field.sh home   (names: nmcli connection show)"
    nmcli connection down "$CON" >/dev/null 2>&1 || true
    echo "Rejoining $home"
    for i in 1 2 3 4 5 6; do
        if nmcli -w 30 connection up "$home" ifname "$DEV" >/dev/null 2>&1; then
            echo "Back on $home"; exit 0
        fi
        echo "  try $i failed, retrying"; sleep 3
    done
    die "Could not rejoin $home. Pick it in the WiFi menu (top right), or move the Jetson closer to the router."
    ;;
status)
    cur="$(active_con "$DEV")"
    echo "WiFi $DEV is on: ${cur:-nothing}"
    echo "Page address on this network: $(phone_url "$DEV")"
    ;;
*)
    die "usage: bash setup/field.sh field|home|status"
    ;;
esac
