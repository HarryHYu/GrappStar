#!/usr/bin/env bash
# Gets the GrappStar files a machine needs, not the whole project (that is more than 6 GB).
#
#   bash get.sh jetson      the programs for the Jetson
#   bash get.sh mac         print files, sheets and programs for the Mac
#
# Type the same line again after a break: it goes on where it stopped. Type it again later: it brings the newest files.
# It never throws away a file you changed or work you committed: when they are in the way it stops, or lays a copy beside the folder
# (tried with 17 kinds of old folders: scripts/test_get.py). The folder is GrappStar in your home folder.
# For tests only: GRAPPSTAR_DIR, GRAPPSTAR_URL and GRAPPSTAR_BRANCH change the folder, the address and the branch.

# The Mac has bash 3.2 and BSD tools: no mapfile, no "timeout", no "mktemp" without a name, no GNU options of sed, cut, paste, sort, stat.
# One byte is one letter in here: else BSD sort, cut and tr stop at a file name with a strange letter ("Illegal byte sequence").
export LC_ALL=C

JETSON="jetson jetson_smart firmware scripts"
MAC="docs/student docs/build docs/safety docs/next_version docs/learn docs/report docs/review docs/rover docs/test_runs base/print_sets base/stages base/spec base/out/d51/physics kedge/pack_v37 kedge/pack_v38 kedge/soil kedge/fw firmware testkit jetson jetson_smart systest scripts"

say() { printf '%s\n' "$*"; }
stop() { printf '\nSTOP: %s\n' "$*"; exit 1; }

# a full disk looks like a broken line or a broken folder. Ask before either is blamed
room() {
  local mb; mb="$(df -Pk "$dir" 2>/dev/null | awk 'NR==2 { print int($4 / 1024) }')"
  [ -n "$mb" ] && [ "$mb" -lt 60 ] || return 0
  stop "the disk is full ($mb MB free, I need 60). Nothing of yours is lost. Your old recordings lie in $dir/jetson/runs and in Videos: move them to a USB stick. Then the same line again."
}

# a step that needs the internet: five tries, each one goes on with what is already there
try() {
  local n
  for n in 1 2 3 4 5; do
    "$@" && return 0
    room
    # the internet is there and it fails twice: then the folder itself is broken, for example by a power cut
    [ "$n" = 2 ] && ( cd / && g ls-remote -q "$url" "refs/heads/$branch" ) >/dev/null 2>&1 && mend
    [ "$n" = 5 ] && break
    say "   The line broke. Try $((n + 1)) of 5 in $((n * 5)) seconds."
    sleep $((n * 5))
  done
  stop "no luck after 5 tries. Is the internet on? Then type the same line again, it goes on from here. If it stops again, send a photo of these lines."
}

# git's own notes in the folder are broken (the power went off while they were written). They go beside the folder, git begins again, all files
# stay where they are: what is not the project's own is copied aside as always (keep_yours), recordings and settings are not touched
mend() {
  local to was
  [ -z "$mended" ] || stop "the folder $dir is broken, and I cannot repair it. Send a photo of these lines."
  mended=yes; to="$(free git)"; was="$(cat "$dir/.git/get_done" 2>/dev/null)"
  say "   The power was off, or something was broken off here. I begin again with git's own notes (the old ones: $to). Your files stay."
  cd "$dir" && mv .git "$to" && git init -q . && : >.git/get_not_done || stop "I cannot repair the folder $dir."
  printf '%s\n' "$was" >.git/get_done
  main "$kind"
  exit
}
mended=""

# after a power cut a file can be empty or end in the middle, although git believes that it is written.
# Is file $1 only the beginning of the project's file $2, or that and zeros behind it? $n: how much of it is there
part_of() {
  [ -f "$1" ] && git cat-file -e "$2" 2>/dev/null || return 1
  n="$(tr -d '\000' <"$1" | wc -c | tr -d ' ')"
  [ "$n" -lt "$(git cat-file -s "$2")" ] && git cat-file blob "$2" | head -c "$n" >.git/get_part && tr -d '\000' <"$1" | cmp -s - .git/get_part
}

# such files are written again; a copy goes aside, in case somebody shortened it himself
cut_files() {
  local f n=0 to=""
  git -c core.quotePath=false diff-files --name-only --diff-filter=M | while IFS= read -r f; do
    part_of "$f" ":$f" || continue
    if [ "$n" -gt 0 ]; then
      [ -n "$to" ] || to="$(free yours)"
      mkdir -p "$to/$(dirname "$f")" && cp -p "$f" "$to/$f" || continue
    fi
    rm -f "$f"
    say "   $f was cut off in the middle. I write it again."
  done
  rm -f .git/get_part
}

# is this file, as it lies here, the one of the newest state, or the beginning of it? Then a git pull that was broken off wrote it, and
# nobody's work is in it
newest() { local n; [ "$(git hash-object --no-filters "$1" 2>/dev/null)" = "$(git rev-parse -q --verify "$ref:$1" 2>/dev/null)" ] || part_of "$1" "$ref:$1"; }
only_newest() {
  local f
  git -c core.quotePath=false diff-files --name-only --diff-filter=M | while IFS= read -r f; do newest "$f" || { echo no; break; }; done | grep -q no && return 1
  return 0
}

g() { git -c http.lowSpeedLimit=1000 -c http.lowSpeedTime=40 "$@"; }

lost() { git ls-files -d | grep -c . ; }       # files that git knows and that are not on the disk

# all files of one folder that are not here yet, in small packets: after a break only the last packet comes again
packets() {
  local tree="$1" name="$2" list n
  while :; do
    list="$(git rev-list --objects --missing=print "$tree" 2>/dev/null | sed -n 's/^?\([0-9a-f]*\).*/\1/p' | sort -u)"
    n="$(printf '%s' "$list" | grep -c .)"
    [ "$n" = 0 ] && return 0
    say "   $name: $n files to go"
    printf '%s\n' "$list" | head -n 150 >.git/get_packet
    try packet
  done
}
packet() { g -c fetch.negotiationAlgorithm=noop fetch -q origin --no-tags --no-write-fetch-head --filter=blob:none --stdin <.git/get_packet; }

# a name beside the folder that is still free
free() { local f="${dir}_$1"; while [ -e "$f" ]; do f="${f}er"; done; printf '%s' "$f"; }

# a name as it must be typed: with quotes when there is a blank in it
quoted() { case "$1" in *[!A-Za-z0-9_./-]*) printf "'%s'" "$1" ;; *) printf '%s' "$1" ;; esac; }

# what lies in a folder besides git and the files that the Mac's Finder leaves everywhere
inside() { ls -A "$1" 2>/dev/null | grep -v -x -e .git -e .DS_Store -e .localized; }

# own work is in the way: say so, change nothing, one line to type
mine() { stop "$1 Nothing was changed. Type: mv $(quoted "$dir") $(quoted "$(free mine)")   Then the same line again. Your own files are then in the folder $(basename "$(free mine)")."; }

# files in an old folder that the project does not know, or that were changed; at most a dozen names
own_files() {
  local t="${TMPDIR:-/tmp}/get_index.$$"; rm -f "$t"
  ( cd "$1" && if git rev-parse -q --verify HEAD >/dev/null; then
      GIT_INDEX_FILE="$t" git read-tree HEAD 2>/dev/null
      { GIT_INDEX_FILE="$t" git ls-files -o --directory; export GIT_INDEX_FILE="$t"; $(command -v timeout >/dev/null && echo timeout 120) git update-index -q --refresh >/dev/null; GIT_INDEX_FILE="$t" git diff-files --name-only --diff-filter=M; } 2>/dev/null
    else inside .; fi ) | grep -v -e "^\.DS_Store$" -e "/\.DS_Store$" | sort -u | head -n 12
  rm -f "$t" "$t.lock"
}

# before all files are written again: whatever is on the disk and is no known version of the project goes into a folder beside it
keep_yours() {
  local to n=0 p
  to="$(free yours)"
  [ -z "$old" ] || git cat-file -e "$old^{tree}" 2>/dev/null || g fetch -q --no-tags --depth 1 --filter=blob:none origin "$old" 2>/dev/null
  for p in "$ref" HEAD "$old"; do [ -n "$p" ] && git ls-tree -r "$p" 2>/dev/null; done | cut -c 13-52 >.git/get_known
  git -c core.quotePath=false ls-tree -r --name-only "$ref" -- $folders | while IFS= read -r p; do [ -f "$p" ] && [ -s "$p" ] && printf '%s\n' "$p"; done >.git/get_here
  git hash-object --no-filters --stdin-paths <.git/get_here | paste - .git/get_here | awk 'NR==FNR { k[$1]; next } !($1 in k)' .git/get_known - | cut -c 42- >.git/get_yours
  while IFS= read -r p; do
    mkdir -p "$to/$(dirname "$p")" && cp -p "$p" "$to/$p" || stop "I cannot lay your file $p aside. Nothing was changed."
    n=$((n + 1))
  done <.git/get_yours
  rm -f .git/get_known .git/get_here .git/get_yours
  [ $n = 0 ] || say "   $n files here were not the project's own. Copies of them are now in $to."
}

# writes all files as they are in the newest state, only for a folder in which nobody has changed anything yet
fresh() { GIT_LFS_SKIP_SMUDGE=1 g read-tree --reset -u HEAD; }

# what to open first. Only files that are really there
next_step() {
  local f q name; q="$(quoted "$dir")"
  say ""
  if [ "$1" = jetson ]; then
    say "What now? Webcam in, then type:   python3 $q/jetson_smart/start.py check"
    say "A Claude works on this Jetson? It reads this first: $dir/jetson/FOR_THE_CLAUDE_ON_THE_JETSON.md"
    return
  fi
  say "What now? Type one of these lines, the file opens by itself:"
  while IFS='|' read -r f name; do
    [ -e "$f" ] && say "   $name:" && say "      open $q/$f"
  done <<EOF
docs/build/today_page/today.html|Every morning, what to do today
docs/student/0_THE_THIN_FOLDER.pdf|On paper, the thin folder with all you need for now
docs/next_version/faster_print/print_these_next/00_READ_THIS_FIRST.pdf|The 3D printer, read this page first, the print files lie beside it
docs/student|All sheets, in envelopes
EOF
}

# writes one of git's settings, and only when it is not there yet: a file that nobody writes cannot be broken by a power cut
setting() { [ "$(git config "$1")" = "$2" ] || git config "$1" "$2"; }

# which folders are on the disk
cone() {
  [ "$(git config core.sparseCheckout)" = true ] && [ "$(git sparse-checkout list 2>/dev/null | sort)" = "$(printf '%s\n' "$@" | sort)" ] && return 0
  rm -f .git/index
  { git sparse-checkout init --cone && git sparse-checkout set "$@"; } >/dev/null 2>&1
  [ "$(git sparse-checkout list 2>/dev/null | grep -c .)" -ge 1 ] || stop "git is too old here ($(git --version)). Send a photo of this line."
}

main() {
  local folders ref f new old        # not local: dir (the last line of the program needs it when it stops), kind, url and branch (mend begins again)
  kind="${1:-}"
  case "$kind" in
    jetson) folders="$JETSON" ;;
    mac) folders="$MAC" ;;
    *) stop "say for which machine: jetson or mac, as the last word of the line." ;;
  esac
  dir="${GRAPPSTAR_DIR:-$HOME/GrappStar}"
  url="${GRAPPSTAR_URL:-https://github.com/HarryHYu/GrappStar.git}"
  branch="${GRAPPSTAR_BRANCH:-dart-v1}"

  if [ "$(uname)" = Darwin ] && ! xcode-select -p >/dev/null 2>&1; then
    xcode-select --install >/dev/null 2>&1
    stop "the Mac first needs a small helper from Apple. A window opens: press Install, wait until it is done, then type the same line again."
  fi
  command -v git >/dev/null || stop "the program git is missing. Type: sudo apt install git   Then the same line again."
  if [ -e "$dir" ] && [ ! -e "$dir/.git" ] && [ -n "$(inside "$dir")" ]; then
    stop "there is already a folder $dir that did not come from here. Give it another name, then type the same line again."
  fi

  # an older try that was not finished (Ctrl C, "checkout failed"), or a git folder of somebody else: it goes aside, nothing in it is changed or deleted
  local aside=""
  if [ -e "$dir/.git" ] && [ ! -e "$dir/.git/get_not_done" ] && [ -n "$(inside "$dir")$(git -C "$dir" rev-parse -q --verify HEAD)" ]; then
    if [ -z "$(git -C "$dir" ls-files | head -n 1)" ] || ! git -C "$dir" rev-parse -q --verify HEAD >/dev/null || { [ "$(git -C "$dir" config core.sparseCheckout)" != true ] && [ "$(git -C "$dir" ls-files -d | grep -c .)" -gt 100 ]; }; then
      [ -e "$dir/.git/get_done" ] && [ -z "$mended" ] && mend          # this program was done here before: only git's notes are broken
      aside="$(free old)"
      mv "$dir" "$aside" || stop "I cannot rename the folder $dir."
      say "An older try was not finished. It now lies in $aside. Nothing in it was changed. Do not delete it: your own files are in there."
      own_files "$aside" | sed 's/^/     /'
    fi
  fi

  mkdir -p "$dir" && cd "$dir" || stop "I cannot make the folder $dir."
  room
  [ -e .git ] || git init -q . || stop "git could not start in $dir."
  [ "$(cd "$(git rev-parse --show-toplevel)" && pwd -P)" = "$(pwd -P)" ] || stop "$dir lies inside another project."

  # one at a time; and locks that a break left behind go away
  local pid died=no
  if [ -e .git/get_pid ]; then
    pid="$(cat .git/get_pid)"
    if [ -n "$pid" ] && [ "$pid" != $$ ] && ps -p "$pid" -o args= 2>/dev/null | grep -q -e "bash.* $kind" -e "get\.sh"; then      # not every bash: after a restart the same number can be a Terminal
      stop "this line is already running in another window. Wait until that one is done."
    fi
    died=yes
  fi
  for f in $folders; do [ ! -d "$f" ] || find "$f" -name __pycache__ -type d -prune -exec rm -rf {} + ; done    # Python makes them again, and a half written one stops it
  if [ $died = yes ] || ! pgrep -x git >/dev/null 2>&1; then
    rm -f .git/*.lock .git/info/*.lock ".git/refs/heads/$branch.lock" ".git/refs/remotes/origin/$branch.lock" .git/objects/pack/tmp_*
  fi
  echo $$ >.git/get_pid
  trap 'rm -f "$dir/.git/get_pid"' EXIT

  # this program was done here before, and now git's settings are gone
  [ -e .git/get_done ] && [ ! -e .git/get_not_done ] && [ -z "$mended" ] && [ -z "$(git config core.sparseCheckout)" ] && mend
  git remote get-url origin >/dev/null 2>&1 || git remote add origin "$url"
  setting lfs.fetchexclude '*'            # the very big old files stay out

  setting gc.auto 0
  setting fetch.unpackLimit 1             # what git writes is on the disk before it goes on: a power cut must not leave empty files behind
  setting core.fsync all                  # (a git older than 2.36 does not know this word and does nothing)
  ref="refs/remotes/origin/$branch"

  say "1 of 3  The list of the newest files ..."
  # new: nothing of yours can be in it, because it never was complete
  new=no
  { [ -e .git/get_not_done ] || ! git rev-parse -q --verify HEAD >/dev/null; } && new=yes
  if [ $new = no ] && [ "$(git symbolic-ref -q --short HEAD)" != "$branch" ]; then
    mine "this folder is on another branch, an old one or your own."
  fi
  if [ $new = no ] && [ "$(git config core.sparseCheckout)" != true ]; then
    say "   This is a copy of the whole project. It stays as it is and only gets the newest files. That can take long."
    say "   Rather a small new one? Hold Ctrl, tap C. Type: mv $(quoted "$dir") $(quoted "$(free mine)")   Then the same line again."
    folders=""
  fi
  [ $new = yes ] && : >.git/get_not_done
  [ $new = yes ] || cut_files
  setting remote.origin.fetch "+refs/heads/$branch:$ref"
  old="$(cat .git/get_done 2>/dev/null)"      # the state this program wrote last time; the same now: no work of your own is in it
  if [ $new = yes ] || { [ -n "$folders" ] && [ "$(git rev-parse HEAD)" = "$old" ]; }; then
    try g fetch -q --no-tags --depth 1 --filter=blob:none origin "+refs/heads/$branch:$ref"
  else
    try g fetch -q --no-tags origin "+refs/heads/$branch:$ref"
  fi

  say "2 of 3  The files ..."
  for f in $folders; do packets "$ref:$f" "$f"; done
  if [ $new = yes ]; then
    git symbolic-ref HEAD "refs/heads/$branch"
    git update-ref "refs/heads/$branch" "$ref"
    git config "branch.$branch.remote" origin
    git config "branch.$branch.merge" "refs/heads/$branch"
    keep_yours
    cone $folders
    try fresh
  else
    if [ "$(git rev-parse HEAD)" != "$(git rev-parse "$ref")" ]; then
      if [ "$(git rev-parse HEAD)" = "$old" ]; then
        # git would write over a file of yours that has the name of a new one
        for f in $(git diff --name-only --no-renames --diff-filter=A HEAD "$ref" -- $folders | tr ' ' '?'); do
          [ -e "$f" ] && newest "$f" && rm -f "$f"
          [ -e "$f" ] && mine "your own file $f has the name of a new file of the project."
        done
        # nothing changed here: then a break in the middle of writing can be repaired by writing all of it again
        if [ -n "$folders" ] && git diff --quiet HEAD -- 2>/dev/null; then
          : >.git/get_not_done; sync
          GIT_LFS_SKIP_SMUDGE=1 g reset -q --keep "$ref"
        elif [ -n "$folders" ] && only_newest; then            # a git pull was broken off here
          : >.git/get_not_done; sync
          git update-ref "refs/heads/$branch" "$ref" && try fresh
        else
          GIT_LFS_SKIP_SMUDGE=1 g reset -q --keep "$ref"
        fi
      else
        # work was committed here and the newest state does not have it
        git merge-base --is-ancestor HEAD "$ref" 2>/dev/null || git merge-base --is-ancestor "$ref" HEAD 2>/dev/null || mine "somebody saved own work in this folder (git commit), and there are newer files too."
        GIT_LFS_SKIP_SMUDGE=1 g merge -q --ff-only "$ref"
      fi || {
        [ -e .git/get_not_done ] || mine "a file was changed here, and the newest files touch it too."
        git update-ref "refs/heads/$branch" "$ref" && try fresh
      }
    fi
    for f in $folders; do
      git sparse-checkout list | grep -qx "$f" || GIT_LFS_SKIP_SMUDGE=1 try g sparse-checkout add "$f"
    done
    # a file that was deleted here comes back
    [ "$(lost)" = 0 ] || git ls-files -d -z | GIT_LFS_SKIP_SMUDGE=1 xargs -0 git checkout -q --
  fi

  say "3 of 3  Check ..."
  [ "$(lost)" = 0 ] || stop "$(lost) files are not there yet. Type the same line again."
  for f in $folders; do [ -d "$f" ] || stop "the folder $f is not there. Type the same line again."; done
  # only the project's own state is remembered as "nothing of yours in it": never a state with own commits
  if [ -n "$folders" ] && [ "$(git rev-parse HEAD)" = "$(git rev-parse "$ref")" ]; then git rev-parse HEAD >.git/get_done; else rm -f .git/get_done; fi
  if [ -n "$aside" ]; then                                   # the settings of the operator page and the lens come along
    ( cd "$aside" && ls jetson/settings.json jetson/calib/*.local.json 2>/dev/null ) | while IFS= read -r f; do
      [ -e "$f" ] || { mkdir -p "$(dirname "$f")"; cp -p "$aside/$f" "$f" && say "   Your $f came along."; }
    done
  fi
  sync                                         # really on the disk, and only then the mark goes away
  rm -f .git/get_not_done .git/get_packet
  say ""
  say "DONE. Everything is in $dir, state of $(git log -1 --format=%cd --date=format:'%d %B %Y, %H:%M')."
  say "Type the same line again whenever you want the newest files."
  next_step "$kind"
}

main "$@"
