#!/usr/bin/env bash
# Gets the GrappStar files a machine needs, not the whole project (that is more than 6 GB).
#
#   bash get.sh jetson      the programs for the Jetson
#   bash get.sh mac         print files, sheets and programs for the Mac
#
# Type the same line again after a break: it goes on where it stopped. Type it again later: it brings the newest files.
# It never throws away a file you changed. The folder is GrappStar in your home folder.
# For tests only: GRAPPSTAR_DIR, GRAPPSTAR_URL and GRAPPSTAR_BRANCH change the folder, the address and the branch.

JETSON="jetson jetson_smart firmware scripts"
MAC="docs/student docs/build docs/safety docs/next_version docs/learn docs/report docs/review docs/rover docs/test_runs base/print_sets base/stages base/spec base/out/d51/physics kedge/pack_v37 kedge/pack_v38 kedge/soil kedge/fw firmware testkit jetson jetson_smart systest scripts"

say() { printf '%s\n' "$*"; }
stop() { printf '\nSTOP: %s\n' "$*"; exit 1; }

# a step that needs the internet: five tries, each one goes on with what is already there
try() {
  local n
  for n in 1 2 3 4 5; do
    "$@" && return 0
    [ "$n" = 5 ] && break
    say "   The line broke. Try $((n + 1)) of 5 in $((n * 5)) seconds."
    sleep $((n * 5))
  done
  stop "no luck after 5 tries. Is the internet on? Then type the same line again, it goes on from here. If it stops again, send a photo of these lines."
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

# writes all files as they are in the newest state, only for a folder in which nobody has changed anything yet
fresh() { GIT_LFS_SKIP_SMUDGE=1 g read-tree --reset -u HEAD; }

# which folders are on the disk
cone() {
  [ "$(git config core.sparseCheckout)" = true ] && [ "$(git sparse-checkout list 2>/dev/null | sort)" = "$(printf '%s\n' "$@" | sort)" ] && return 0
  rm -f .git/index
  { git sparse-checkout init --cone && git sparse-checkout set "$@"; } >/dev/null 2>&1
  [ "$(git sparse-checkout list 2>/dev/null | grep -c .)" -ge 1 ] || stop "git is too old here ($(git --version)). Send a photo of this line."
}

main() {
  local kind="${1:-}" folders
  local url branch ref f new old        # dir is not local: the last line of the program needs it when it stops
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
  if [ -e "$dir" ] && [ ! -e "$dir/.git" ] && [ -n "$(ls -A "$dir" 2>/dev/null)" ]; then
    stop "there is already a folder $dir that did not come from here. Give it another name, then type the same line again."
  fi

  # an older try to get the whole project, not finished: it goes aside, nothing in it is deleted
  if [ -e "$dir/.git" ] && [ ! -e "$dir/.git/get_not_done" ] && [ "$(git -C "$dir" config core.sparseCheckout)" != true ]; then
    if [ -z "$(git -C "$dir" ls-files | head -n 1)" ] || [ "$(git -C "$dir" ls-files -d | grep -c .)" -gt 100 ]; then
      f="${dir}_old"; while [ -e "$f" ]; do f="${f}er"; done
      mv "$dir" "$f" || stop "I cannot rename the folder $dir."
      say "An older try was not finished. It now lies in $f. Look into it: is nothing of yours in it? Then you may delete it."
    fi
  fi

  mkdir -p "$dir" && cd "$dir" || stop "I cannot make the folder $dir."
  [ -e .git ] || git init -q . || stop "git could not start in $dir."
  [ "$(cd "$(git rev-parse --show-toplevel)" && pwd -P)" = "$(pwd -P)" ] || stop "$dir lies inside another project."

  # one at a time; and locks that a break left behind go away
  local pid died=no
  if [ -e .git/get_pid ]; then
    pid="$(cat .git/get_pid)"
    if [ -n "$pid" ] && [ "$pid" != $$ ] && ps -p "$pid" -o args= 2>/dev/null | grep -q bash; then
      stop "this line is already running in another window. Wait until that one is done."
    fi
    died=yes
  fi
  if [ $died = yes ] || ! pgrep -x git >/dev/null 2>&1; then
    rm -f .git/*.lock .git/info/*.lock ".git/refs/heads/$branch.lock" ".git/refs/remotes/origin/$branch.lock" .git/objects/pack/tmp_*
  fi
  echo $$ >.git/get_pid
  trap 'rm -f "$dir/.git/get_pid"' EXIT

  git remote get-url origin >/dev/null 2>&1 || git remote add origin "$url"
  git config lfs.fetchexclude '*'            # the very big old files stay out

  git config gc.auto 0
  ref="refs/remotes/origin/$branch"

  say "1 of 3  The list of the newest files ..."
  # new: nothing of yours can be in it, because it never was complete
  new=no
  { [ -e .git/get_not_done ] || ! git rev-parse -q --verify HEAD >/dev/null; } && new=yes
  if [ $new = no ] && [ "$(git config core.sparseCheckout)" != true ]; then
    say "   This is a copy of the whole project. It stays as it is and only gets the newest files."
    folders=""
  fi
  [ $new = yes ] && : >.git/get_not_done
  git config remote.origin.fetch "+refs/heads/$branch:$ref"
  old="$(cat .git/get_done 2>/dev/null)"      # the state this program wrote last time; the same now: no work of your own is in it
  if [ $new = yes ] || { [ -n "$folders" ] && [ "$(git rev-parse HEAD)" = "$old" ]; }; then
    try g fetch -q --no-tags --depth 1 --filter=blob:none origin "+refs/heads/$branch:$ref"
  else
    try g fetch -q --no-tags origin "+refs/heads/$branch:$ref"
  fi
  if [ $new = no ] && [ "$(git symbolic-ref -q --short HEAD)" != "$branch" ]; then
    stop "this folder is on another branch. Type: cd $dir && git checkout $branch   Then the same line again."
  fi

  say "2 of 3  The files ..."
  for f in $folders; do packets "$ref:$f" "$f"; done
  if [ $new = yes ]; then
    git symbolic-ref HEAD "refs/heads/$branch"
    git update-ref "refs/heads/$branch" "$ref"
    git config "branch.$branch.remote" origin
    git config "branch.$branch.merge" "refs/heads/$branch"
    cone $folders
    try fresh
  else
    if [ "$(git rev-parse HEAD)" != "$(git rev-parse "$ref")" ]; then
      if [ "$(git rev-parse HEAD)" = "$old" ]; then
        # nothing changed here: then a break in the middle of writing can be repaired by writing all of it again
        [ -n "$folders" ] && git diff --quiet HEAD -- 2>/dev/null && : >.git/get_not_done
        GIT_LFS_SKIP_SMUDGE=1 g reset -q --keep "$ref"
      else
        GIT_LFS_SKIP_SMUDGE=1 g merge -q --ff-only "$ref"
      fi || {
        [ -e .git/get_not_done ] && stop "the line broke. Type the same line again, it goes on from here."
        stop "a file was changed here, and the newest files touch it too. Type: cd $dir && git stash   Then the same line again."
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
  [ -n "$folders" ] && git rev-parse HEAD >.git/get_done
  rm -f .git/get_not_done .git/get_packet
  say ""
  say "DONE. Everything is in $dir, state of $(git log -1 --format=%cd --date=format:'%d %B %Y, %H:%M')."
  say "Type the same line again whenever you want the newest files."
}

main "$@"
