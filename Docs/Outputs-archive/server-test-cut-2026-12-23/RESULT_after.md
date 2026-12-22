# 試し切りのやり直しの結果（台帳 3-321、書き換えの後、2026-12-23）

## 結論

**合格。前は気づけたのに気づけなくなった誤りで、守りの無いものは 0 件。**

- 元の 11 本で気づけた 1,283 通りのうち、928 通りは書き換えた後の 9 本でも気づける。
- 気づけなくなった 355 通りは、319 通りを今の版の外の試験が守り、36 通りは前回「消したままでよい」「実害は小さい」と判断したもの。
- 前は気づけず、今は気づけるようになったものが 80 通りある。
- 前回「実害あり」とした 12 通りは、すべて気づけるようになった（10 通りは 9 本、M0215 と H02 は外の試験）。

書き換えた後の 9 本は 821 件。何も壊さない版 10 通りを 9 本並列で流して、失敗は 0。

## 数の表

| 区域 | 前に落ちた | 今も落ちる | (ア) 外の試験が守る | (イ) 前回の判断で消したまま | 残った | 新しく落ちるようになった |
|---|---:|---:|---:|---:|---:|---:|
| A 画面の処理 | 180 | 169 | 9 | 2 | 0 | 17 |
| B 画面とバッチ | 150 | 106 | 25 | 19 | 0 | 18 |
| C MCP | 85 | 85 | 0 | 0 | 0 | 2 |
| D LTX のアダプター | 204 | 159 | 44 | 1 | 0 | 21 |
| E API と MiniMax H3 | 210 | 153 | 57 | 0 | 0 | 3 |
| 12 ファイルの外の製品コード | 324 | 138 | 176 | 10 | 0 | 3 |
| 対応表の行と型 | 129 | 118 | 7 | 4 | 0 | 16 |
| 手で作ったもの | 1 | 0 | 1 | 0 | 0 | 0 |
| 合計 | 1,283 | 928 | 319 | 36 | 0 | 80 |

- 流した版は 2,149 通り。前も今も落ちないものは 786 通り。
- 前に落ちた数は、前回の記録の 1,277 より 6 多い。前回は対応表の行の一部を速い 5 本でしか流しておらず、M1849〜M1854 を「落ちない」と数えていた。今回、元の 11 本で流し直すと落ちた。6 通りとも、書き換えた後の 9 本でも落ちる。

## 残ったもの

無し。

## (ア) 外の試験が守る 319 通り

記録に頼らず、今の版の外の試験を流して、1 通りごとに落ちる試験を 1 件以上確かめた。

- 前回から外の試験が頼りだったもの: 303 通り。
- 前回は見逃しだったが、足した試験と移した試験が守るようになったもの: 8 通り（M0155 M0215 M1231 M1232 M1757 M1758 M1759 H02）。
- 元の 11 本の「残す・まとめる」が守っていたが、9 本では落ちなくなったもの: 8 通り。

| 番号 | 場所 | 元はどの試験が見つけていたか | 今守っている外の試験 |
|---|---|---|---|
| M0017 | `api/generate.py` 256 | `test_validation.py::test_ltx_inpaint_and_retake_accept_empty_prompt_and_keep_nag_guard` | `test_gradio_batch_fullstack.py::test_batch_nag_enabled_reaches_server_job_request` |
| M1047 | `gradio_ui/handlers.py` 1170 | `test_gradio_handlers.py::test_generate_adapter_resolution_not_128_errors_zero_calls` | `test_gradio_constraints.py::test_generate_h3_precheck_rejects_ltx_grid_with_zero_calls` |
| M1451 | `gradio_ui/constraints.py` 239 | 同上 | `test_gradio_constraints.py::test_shape_precheck_ltx_unchanged` |
| M1436 | `gradio_ui/comfort.py` 446 | `test_gradio_handlers.py::test_build_spill_rows_normal` | `test_gradio_ltx_comfort.py::test_frames_for_budget_matches_the_webui` |
| M1444 | `gradio_ui/comfort.py` 560 | 同上 | `test_gradio_ltx_comfort.py::test_cells_of_each_source` |
| M1745 | `services/upload_store.py` 67 | `test_validation.py::test_ten_conditioning_images_accepted` | `test_smoke.py::test_upload_image` |
| M1750 M1752 | `services/upload_store.py` 85・90 | 同上 | `test_smoke.py::test_i2v_smoke_generation` |

この 8 通りは、通った行の記録で絞らず 9 本の全件を流しても落ちなかった。

守りの件数が多い外の試験は次のとおり。後で減らすときは、測り直しが要る。

`test_join_api` 32、`test_chain_reference` 20、`test_gradio_h3_scope` 17、`test_video_io` 17、`test_end_source_chain` 16、`test_chain` 15、`test_gradio_h3_edit` 14、`test_v2v_chain` 14、`test_gradio_ltx_comfort` 14、`test_outpaint_api` 13、`test_a2v_chain` 12、`test_gradio_presets` 12

## (イ) 前回の判断で消したままの 36 通り

- 飛ばした行の理由の文: M0359 M0360 M0384 M0385 M0387 M0388 M0389 M1090
- 参照動画の欄が押せるようになる: M0408 M0409 M1091 M1093 M1097
- Negative の欄が押せるようになる: M0410 M0411
- 言語を切り替えたときの選択肢: M0443 M0445 M0448
- 合計フレームの上限の文: M1539 M1540 M1542
- 画面を切ったときのルートの案内: M1585 M1588 M1589 M1590 M1591 M1592 M1593
- 選べる値の型が「何でも可」に広がる: M2133 M2134 M2139 M2140
- 鍵の無いサーバーへの余分な見出し: M0175 ／ 使われない戻り値: M1083 ／ モックだけ: M0720 ／ ログの 1 行: M0219

## 行の側からの確かめ

元の 11 本か外の試験が通っていた製品コードの行で、今は誰も通らないのは 11 行だけ（読み込みのときに一度だけ通る行を除く）。どれも (イ) の場所にある。

`main.py` 469／`gradio_ui/ui.py` 393–397・399・2064・2071／`gradio_ui/validation.py` 58–59

前回、「消した後に誰も通らなくなる」とした 27 行のうち、残りの 16 行は通るようになった。

## 測ったもの

- 製品コードはコミット 1d2b8391 と同じ。試験はコミット 78fed518 に、書き換えた写し 13 ファイルを重ね、元の MiniMax H3 の 3 本を除いたもの。写しの指紋は `out/new_tests_sha256.txt`。
- 測っている間に、リポジトリの側で `test_ltx25_adapter.py`・`test_ltx_runner_payload.py`・`test_mcp_tools_generate.py` が変わった。この 3 本で気づけていた 454 通りを変わった後の 3 本で流し直し、454 通りすべてで落ちた（指紋は `out/now_tests_sha256.txt`）。表の数は、写しの版のもの。
- 2 時 9 分の時点で、リポジトリにはほかにも変更があった。製品コード 3 本と外の試験 10 本で、差はコメントと説明の文、`test_stage2_window.py` への 1 件の追加だけだった。流し直してはいない。
- 通った行の記録のときだけ、`scope="module"` を `"function"` に替えた。場所は `test_gradio_ui.py` の 3 か所と、`test_gradio_handlers.py` の 1 か所（`built_ui`）。

## 限界

- 前回の限界は、そのまま残る（`RESULT.md` の「限界」）。画面の配置、案内の文、多言語の文、見た目、ログの行、本物のワーカーと GPU は測っていない。
- 同じ壊し方での比べ方なので、壊していない行で弱くなった所は見つからない。壊す行は「消す」試験が通る行を優先して選んでおり、「まとめる」試験だけが通る行は少なめ。
- 最初の 1 件が落ちたところで止めた。`mutants_after.tsv` の「今落ちた試験」は 1 件だけの記録で、ほかに落ちる試験があるかは分からない。
- 対応表の行のうち 142 通りは、元の 11 本の残り 6 本で落ちたかどうかを確かめていない。9 本では落ちないが、142 通りとも今の版の外の試験が落ちることは確かめた。
- 「消したままでよい」の判断は前回のもので、今回は見直していない。

## 置いたもの

- `mutants_after.tsv`: 2,149 通りの、前と今の結果
- `tool/go9.sh`（9 本を流す）、`tool/go9_out.sh`（外の試験を流す）、`tool/after9.py`（表を作る）
- `base_new/`: 測った版の写し
