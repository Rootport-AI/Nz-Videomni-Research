# 外の試験（今の版）を流す: go9_out.sh <番号の一覧> <結果> <本数> [追加の引数]
source "$(dirname "$0")/env.sh"; cd "$CUT/base_new"
ids="$1"; out="$2"; w="$3"; shift 3
"$PY" "$CUT/tool/runner.py" run --base "$CUT/base_new" --work "$CUT/work" --mutants "$CUT/out/all_mutants.json" --only "$ids" --cover "$CUT/out/cover_out9.json" --tests "$CUT/tool/tests_out.txt" --dur "$CUT/out/base_out9.json" --out "$out" --workers "$w" --reuse --prefix n --first-fail --timeout 3600 "$@"
