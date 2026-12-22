source "$(dirname "$0")/env.sh"; cd "$CUT/base"
"$PY" "$CUT/tool/runner.py" run --base "$CUT/base" --work "$CUT/work" --mutants "$1" --cover "$CUT/out/cover_out_all.json" --tests "$CUT/tool/tests_out.txt" --dur "$CUT/out/base_out.json" --out "$CUT/out/results_out.jsonl" --only "$2" --workers "$3" --warm --reuse --prefix o --first-fail --timeout 3600
