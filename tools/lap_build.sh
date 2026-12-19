#!/bin/bash
# The lap build, its checks and the comparison with the build before it (docs/build.md).
#
#   bash tools/lap_build.sh <version> <previous version> [render station ...]
#   bash tools/lap_build.sh 0.40.5 0.40.4 2250 59700
#
# Run it from the checkout or worktree that holds the commit to build (the coordinator's staging worktree), with
# config/package.yaml already saying <version>. One log per step goes to the main checkout's out/logs/build_v<version>/
# (chk_<name>.log for the checks, compare.log for tools/build_compare.py). The chain stops at the first build step
# that fails; a check that fails does not stop it. About 58 minutes of build and 8 of checks; each render about 25 s.
# Renders go to work/review_builds/v<version>/ in the main checkout (private, not in git).
V=$1; P=$2
[ -z "$V" ] || [ -z "$P" ] && { echo "usage: bash tools/lap_build.sh <version> <previous version> [render station ...]"; exit 2; }
shift 2
W=$(pwd)
M=$(cd "$(git rev-parse --git-common-dir)/.." && pwd)        # the main checkout (out/, work/ and .venv live there)
PY=$M/.venv/Scripts/python.exe
[ -x "$PY" ] || PY=python
L=$M/out/logs/build_v$V
R=$M/work/review_builds/v$V
grep -q "version: \"$V\"" config/package.yaml || { echo "config/package.yaml does not say version \"$V\""; exit 2; }
mkdir -p "$L"
git rev-parse --short HEAD > "$L/commit.txt"; date +%H:%M > "$L/start.txt"
run() { n=$1; shift; echo "step $n $(date +%H:%M)"; "$PY" "pipeline/$n.py" "$@" > "$L/$n.log" 2>&1; rc=$?; if [ $rc -ne 0 ]; then echo "FAILED $n rc=$rc"; tail -20 "$L/$n.log"; exit $rc; fi; }
run build_track lap
run collision lap
run horizon lap
run sound lap
run rf2_files lap
run aiw lap --variants
run hoardings
run textures lap
run cameras lap
run package_files lap
git checkout -- assets/hoardings
date +%H:%M > "$L/end.txt"
chk() { n=$1; shift; "$PY" "$@" > "$L/chk_$n.log" 2>&1; echo "check $n $? $(date +%H:%M)"; }
chk pad_on_road tools/pad_on_road.py build/lap
chk walls_on_pad tools/walls_on_pad.py build/lap
chk feet_on_pad tools/feet_on_pad.py build/lap
chk sign_level tools/sign_level_check.py build/lap
chk popin tools/popin_check.py build/lap --from 0 --to 61000
chk lone_piers tools/lone_piers.py build/lap
chk marker_posts tools/marker_posts.py build/lap
chk fence_runs tools/fence_runs.py build/lap
chk film_check tools/film_check.py build/lap --tag "v$V" --prev "v$P" --no-render
chk release tools/release_check.py build/lap
chk alpha tools/alpha_cost.py build/lap 2000 2250 13500 13850 59700
"$PY" tools/build_compare.py "$L" --prev "$M/out/logs/build_v$P" > "$L/compare.log" 2>&1
echo "compare $? $(date +%H:%M)"; sed -n '/^new on the tarmac/,$p' "$L/compare.log"
if [ $# -gt 0 ]; then
  mkdir -p "$R"
  for st in "$@"; do "$PY" tools/render_offline.py build/lap "$st" "$R/r_$st.png" --triple --res 1280x720 --height 0.9 > "$R/r_$st.log" 2>&1; echo "render $st $? $(date +%H:%M)"; done
fi
echo "ALL DONE $(date +%H:%M)"
