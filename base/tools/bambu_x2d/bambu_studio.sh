#!/bin/bash
# The real Bambu Studio on a Linux computer without a desktop, only its command line. Nothing is installed: everything lives in one folder.
#   BAMBU_HOME=/some/empty/folder tools/bambu_x2d/bambu_studio.sh get        fetches it from Flathub (0.7 GB to load, 2.5 GB on disk). Ubuntu or Debian
#   BAMBU_HOME=/some/empty/folder tools/bambu_x2d/bambu_studio.sh run ...    runs it, without internet; it sees only $BAMBU_WORK (default: the temp folder)
# Its window asks for a "yes" to the maker's terms of use: that is for the owner of the printer to give, so the window is not used here.
set -e
B=${BAMBU_HOME:?set BAMBU_HOME to a folder}
T=$B/tools; L=$T/usr/lib/x86_64-linux-gnu
if [ "$1" = get ]; then
  mkdir -p "$B/debs" "$T" "$B/home" "$B/fpsys"; cd "$B/debs"
  apt-get download $(apt-get install -s --no-install-recommends flatpak bubblewrap | awk '/^Inst/{print $2}' | sort -u)
  for d in *.deb; do dpkg -x "$d" "$T"; done; rm -rf "$B/debs"
  export FLATPAK_USER_DIR=$B/fp FLATPAK_SYSTEM_DIR=$B/fpsys FLATPAK_BWRAP=$T/usr/bin/bwrap XDG_DATA_HOME=$B/xdg XDG_CACHE_HOME=$B/xdgc LD_LIBRARY_PATH=$L
  F="$T/usr/bin/flatpak --user"
  $F remote-add --if-not-exists flathub https://dl.flathub.org/repo/flathub.flatpakrepo
  $F install -y --noninteractive --no-related flathub com.bambulab.BambuStudio
  $F list
  exit
fi
[ "$1" = run ] && shift
W=${BAMBU_WORK:-${TMPDIR:-/tmp}}
APP=$B/fp/app/com.bambulab.BambuStudio/current/active/files
RT=$(ls -d "$B"/fp/runtime/org.gnome.Platform/x86_64/*/active/files | tail -1)
mkdir -p "$B/home"
export LD_LIBRARY_PATH=$L
exec "$T/usr/bin/bwrap" --die-with-parent --unshare-net --unshare-pid --unshare-uts --unshare-ipc \
  --ro-bind "$RT" /usr --ro-bind "$APP" /app --symlink usr/lib /lib --symlink usr/lib64 /lib64 --symlink usr/bin /bin --symlink usr/sbin /sbin \
  --ro-bind "$RT/etc" /etc --proc /proc --dev /dev --tmpfs /tmp --bind "$B/home" /home --bind "$W" "$W" \
  --clearenv --setenv HOME /home --setenv LC_ALL C.UTF-8 --setenv LD_LIBRARY_PATH /app/lib --setenv PATH /app/bin:/usr/bin --chdir "$W" /app/bin/bambu-studio "$@"
