source "$(dirname "$0")/env.sh"; cd "$CUT/base"
"$PY" "$CUT/tool/runner.py" run --base "$CUT/base" --work "$CUT/work" --mutants "$CUT/out/m67.json" --only "$CUT/out/ids_67.txt" --cover "$CUT/out/cover11_all.json" --tests "$CUT/tool/tests11.txt" --dur "$CUT/out/base11.json" --out "$CUT/out/results.jsonl" --workers 10 --reuse
