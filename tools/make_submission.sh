#!/usr/bin/env bash
# Build the course submission zip from the committed repo (git archive: tracked files only, so no SMPL, prior,
# People-Snapshot or Anim-NeRF data can end up in it).
#   bash tools/make_submission.sh            -> ../submission/VPSkin_PS2_submission.zip
#   bash tools/make_submission.sh --worktree -> same, from the uncommitted working tree (a preview, not for handing in)
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"; OUT="$REPO/../submission"; NAME="VPSkin_PS2_submission"
cd "$REPO"
STAGE="$(mktemp -d)"; mkdir -p "$STAGE/$NAME" "$OUT"
if [ "${1:-}" = "--worktree" ]; then
  COMMIT="$(git rev-parse --short HEAD) plus uncommitted changes"
  mkdir -p "$STAGE/$NAME/code"
  git ls-files -co --exclude-standard -- . ':!output' ':!data' ':!results' ':!.github' \
    | while IFS= read -r f; do [ -f "$f" ] && echo "$f"; done \
    | tar -cf - -T - | tar -x -C "$STAGE/$NAME/code"
else
  [ -z "$(git status --porcelain -- . ':!output' ':!data')" ] || { echo "commit first: working tree is dirty"; git status --short; exit 1; }
  COMMIT="$(git rev-parse --short HEAD)"
  git archive --format=tar --prefix="$NAME/code/" HEAD \
    -- . ':!results' ':!.github' | tar -x -C "$STAGE"
fi
cp report/report.pdf "$STAGE/$NAME/VPSkin_report.pdf"
cp report/supplement.pdf "$STAGE/$NAME/VPSkin_supplement.pdf"
cp notebooks/vpskin_kaggle.ipynb "$STAGE/$NAME/"
# results once at zip root; skip smoke_mock fixtures
mkdir -p "$STAGE/$NAME/results"
tar -C results --exclude=smoke_mock -cf - . | tar -C "$STAGE/$NAME/results" -xf -
( cd "$STAGE" && rm -f "$OUT/$NAME.zip" && python -c "import shutil,sys; shutil.make_archive(sys.argv[1], 'zip', '.', sys.argv[2])" "$OUT/$NAME" "$NAME" )
python - "$OUT/$NAME.zip" <<'PY'
import sys, zipfile
z = zipfile.ZipFile(sys.argv[1]); n = z.namelist()
bad = [f for f in n if f.lower().endswith((".pkl", ".npz", ".npy", ".pth", ".hdf5", ".ply"))]
print(f"{sys.argv[1]}: {len(n)} files, {sum(i.file_size for i in z.infolist())/1e6:.1f} MB unpacked; licensed-looking files: {bad or 'none'}")
PY
