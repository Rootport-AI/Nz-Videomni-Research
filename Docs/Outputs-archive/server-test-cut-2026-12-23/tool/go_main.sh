source "$(dirname "$0")/env.sh"; cd "$CUT/base"
"$PY" "$CUT/tool/runner.py" run --base "$CUT/base" --work "$CUT/work" --mutants "$1" --cover "$CUT/out/cover11.json" --tests "$CUT/tool/tests11.txt" --dur "$CUT/out/base11.json" --out "$CUT/out/results.jsonl" --workers "$2" --warm --reuse
