# 書き換えた後の 9 本を同じ壊し方で流す: go9.sh <番号の一覧> <結果> <本数> [追加の引数]
source "$(dirname "$0")/env.sh"; cd "$CUT/base_new"
ids="$1"; out="$2"; w="$3"; shift 3
"$PY" "$CUT/tool/runner.py" run --base "$CUT/base_new" --work "$CUT/work" --mutants "$CUT/out/all_mutants.json" --only "$ids" --cover "$CUT/out/cover9.json" --tests "$CUT/tool/tests9.txt" --dur "$CUT/out/base9.json" --out "$out" --workers "$w" --warm --reuse --prefix n "$@"
