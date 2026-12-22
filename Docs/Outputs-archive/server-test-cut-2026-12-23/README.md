# サーバー側の試験を減らしたときの測定（2026-12-23）

本体（Nz-Videomni）のサーバー側の試験 11 本を、重なっている分だけ減らしました。その前と後で、製品コードの写しをわざと 2,149 通り壊し、試験が気づけるかを測った記録です。作業の全体と数字の正本は、本体の [`VERIFICATION_LOG.md`](https://github.com/Rootport-AI/Nz-Videomni/blob/main/Docs/VERIFICATION_LOG.md) §279 です。

## 結論

- 減らす前は気づけたのに気づけなくなった誤りで、守りの無いものは 0 でした。
- 11 本が気づけた誤りのうち 319 通りは、いまは 11 本の外の試験が守っています。**外の試験を減らすときは、測り直してください**（頼りの大きいファイルは [`RESULT_after.md`](RESULT_after.md) の「(ア)」）。
- 画面の配置・案内の文・翻訳の文・見た目・ログの行・本物のワーカー・GPU は、測っていません。

## 入っているもの

- [`RESULT.md`](RESULT.md)・[`mutants.tsv`](mutants.tsv): 減らす前の測定（まとめと、1 通りごとの結果）
- [`RESULT_after.md`](RESULT_after.md)・[`mutants_after.tsv`](mutants_after.tsv): 減らした後の測定（同じ形）
- `map_A.tsv`〜`map_E.tsv`: 元の試験 935 件が、いまどこで確かめられているか（列は、元のファイル・元の名前・残す KEEP／まとめる MERGE／消す DELETE・いまの場所か理由）
- `out/all_mutants.json`: 壊し方の一覧。`tool/`: 測定の台本

作業用の一時フォルダから、2026-12-23 に写しました。`tool/env.sh` だけは、本体の場所を環境変数 `REPO` で渡す形に変えています。測り直すのに使うのは、`env.sh`・`runner.py`・`cutplug.py`・`lost9.py` と、一覧の `*.txt` です。ほかの台本の多くは、入れていない途中の記録（`out/` のほかのファイルと `merged.json`）を読むので、そのままでは動きません。

## もう一度流すとき（Windows の Git Bash）

1. このフォルダを作業場所へ写し、その中に `base` と `work` のフォルダを作る。
2. `base` に、本体の版 `1d2b8391` の全ファイル（1,146 本）を置く: `git -C <本体> -c core.autocrlf=true archive 1d2b8391 | tar -x -C base`。壊す場所をファイルの先頭からのバイト数で持っているので、改行が CRLF の写しでないとずれます。
3. `export REPO=<本体>`（ドライブ名から `/` 区切り）のあと、`RESULT.md` の最後の節の 1 と 2 を流す。2 の `--out` は `$CUT/out/results9.jsonl` にする。外の試験を測るときは、一覧に `tool/tests_out.txt` を渡す。
4. `RESULT.md` の 3 の代わりに `"$PY" "$CUT/tool/lost9.py" "$CUT"` で、気づけなくなった番号を挙げ、`mutants_after.tsv` の同じ番号と見比べる。

製品コードが `1d2b8391` から変わった行の壊し方は、そのままでは使えません（元の文字列と合わないと止まります）。
