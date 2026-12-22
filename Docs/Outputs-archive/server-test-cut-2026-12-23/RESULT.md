# 試し切りの結果（台帳 3-321、2026-12-22〜23）

## 結論

- 「消す」386 件を外すと、**実害のある見逃しが 4 か所**できる。4 か所とも、約 25 行の試験を足せばふさがる（足した版で確かめた）。
- ほかの「消す」は、判定のまま消してよい。残りの見逃しは、画面の文、画面を見れば分かる動き、結果の変わらない行だった。
- この結果は、「まとめる」403 件をいまの形のまま残した場合のもの。まとめた後は、同じ壊し方で測り直す（最後の節）。

## 数の表

写しで 11 本を流すと 1,162 件すべて合格（元のリポジトリと同じ件数）。何も壊さない版 10 通りを 10 本並列で流しても失敗は 0。
「消す」を外した 698 件も、単独で全件合格（順番への依存は無い）。

壊した版は 2,149 通り。内訳は、機械で選んだもの 1,840、対応表の行を 1 行ずつ壊したもの 292、型をゆるめたもの 13、手で作ったもの 4。

| 区域 | 壊した数 | (あ) 残す・まとめるが落ちた | (い) 11 本では消すだけが落ちたが、外の試験が守る | (い) 本当の見逃し | (う) 11 本では誰も落ちない |
|---|---:|---:|---:|---:|---:|
| A 画面の処理 | 268 | 163 | 9 | 8 | 88 |
| B 画面とバッチ | 238 | 99 | 30 | 21 | 88 |
| C MCP | 88 | 85 | 0 | 0 | 3 |
| D LTX のアダプター | 384 | 151 | 42 | 11 | 180 |
| E API と MiniMax H3 | 362 | 152 | 57 | 1 | 152 |
| 12 ファイルの外の製品コード | 500 | 139 | 172 | 13 | 176 |
| 対応表の行と型（D 171、E 134） | 305 | 109 | 7 | 7 | 182 |
| 手で作ったもの | 4 | 0 | 0 | 1 | 3 |
| 合計 | 2,149 | 898 | 317 | 62 | 872 |

- (う) 872 の内訳: 外の試験が落ちた 288、外の試験でも落ちない 190、外の試験を流していない 394。(う) は「消す」を外しても変わらない。
- 壊す行は「消す試験だけが通る行」「消す試験が多い行」を優先して選んだ。見逃しの割合（62 / 2,149）は、製品コード全体の割合としては読めない。

行の側からも全数で調べた。製品コード 273 ファイルで、「消す」試験だけが通る行は 640 行。そのうち 11 本の外の試験も通らず、消した後に誰も通らなくなるのは 27 行だけだった。

`main.py` 469／`gradio_ui/handlers.py` 401–403／`gradio_ui/ui.py` 393–397・399・2064・2071／`gradio_ui/validation.py` 58–59／`services/engines/ltx/adapter.py` 1461・1651／`services/engines/ltx25/adapter.py` 803–808／`services/pipeline_manager.py` 2070・2452／`services/video_io.py` 73・74・85

## 本当の見逃し 62 件

### 実害あり（12 件、4 か所）: 試験を足す

| 場所 | 起きること | いま守っている「消す」試験 | 推奨 |
|---|---|---|---|
| `services/engines/ltx/adapter.py` 2272・2277・2278（M0786 M0788 M0789 M0790 M1272） | LTX 2.3 のワーカーへ `--no-te-offload` と `--no-dit-cpu-load` が黙って届かなくなる | `test_child_env_carries_no_2_3_engine_knobs` | (1) を足す。判定の理由は LTX 2.5 の側だけを見ていた |
| `gradio_ui/batch.py` 511（M0215） | バッチの行の画像の強さが、先頭のキーフレームではなくファイル名の順で決まる | `test_row_image_strength_picks_lowest_frame_idx_else_default` | (2) 残す試験の素材の名前を 1 語変える |
| `gradio_ui/handlers.py` 401–403（M0297 M1012 M1014 M1016 M1017） | 失敗・取り消しで終わったジョブの表示が壊れる | `test_poll_loop_uses_graceful_progress_text` | (3) を足す。消す試験も文の中身は見ていない |
| `services/pipeline_manager.py` 2070（H02、手で作成） | 切り抜きつきの連結のジョブが失敗する。アプリ全体で切り抜きを流す試験が無くなる | `test_a_plain_chain_survives_the_optional_knobs_on_ltx25`、`test_crop_output_is_not_refused_on_ltx25` | (4) を足す。いまも守られていない 2452 行（1 本の生成）も守れる |

### 実害は小さい（8 件）

| 場所 | 起きること | 推奨 |
|---|---|---|
| `gradio_ui/batch.py` 1150（M0245） | バッチの実行役が呼ぶたびに別物になり、停止と二重起動の防止が効かない | 余力があれば、残す試験に `assert get_runner() is get_runner()` を 1 行足す |
| `api/models.py` 601・626・641・715・1571・1579・1582（M2133–M2136、M2139–M2141） | 選べる値の型が「何でも可」に広がっても気づかない。画面からは届かず、API を直接使う人だけに関わる | 消したままでよい。同じ形の 6 つの型（`pi_h3`、`pipeline`、`stage2_window`、連結の `vae_mode`）は、いまも守られていない |

### 消したままでよい（42 件）

- **画面で分かる動き、画面の文（22 件）**
  - 参照動画の欄が押せるようになる: M0408 M0409 M1091 M1093 M1097
  - Negative の欄が押せるようになる: M0410 M0411
  - 言語を切り替えたときの選択肢: M0443 M0445 M0448
  - 飛ばした行の理由の文: M0359 M0360 M0384 M0385 M0387 M0388 M0389 M1090
  - 完了の文: M1004
  - 合計フレームの上限の文（画面からは届かない）: M1539 M1540 M1542
- **結果が変わらない、または影響なし（13 件）**
  - 画面を切ったときのルートの案内: M1585 M1588–M1593
  - 別の検査が同じ 422 を返す: M0155
  - 鍵の無いサーバーは余分な見出しを見ない: M0175
  - ワーカーは PYTHONPATH が無くても起動する: M0849 M0850 M0851
  - 戻り値が使われない: M1083
- **モックの側だけ（6 件）**: M0720 M1231 M1232 M1757 M1758 M1759（M0720 のほかは (4) を足せば守れる）
- **ログの 1 行だけ（1 件）**: M0219

## 足す試験

下の 4 つを足した版で、関係する壊し方だけを流して確かめた。

- (1)〜(3): 41 通りのうち、落ちるものが 11 から 29 に増え、減ったものは無い。実害ありの 11 件はすべて落ちた。
- (4): H02 と、いまも守られていない H01・H03・H04 が落ちた。
- (1) は値の「1」と「0」も見る。これはいまの試験でも守られていない。

差分の形のものは `out/add_tests.diff`。

```diff
--- a/tests/test_chain.py
+++ b/tests/test_chain.py
@@ -761,3 +761,10 @@
     }
     # Nothing was reserved: a 422 never leaves a job behind.
     assert client.get("/api/v1/jobs").json() == []
+
+
+@pytest.mark.parametrize("path, extra", [("generate", {"num_frames": 9}), ("generate/chain", {"clips": [{"num_frames": 25}, {"num_frames": 25}]})])
+def test_crop_output_completes_and_the_result_says_the_cropped_size(client, path, extra):
+    r = client.post(f"/api/v1/{path}", json={"prompt": "p", "width": 384, "height": 256, "crop_output": {"width": 256, "height": 192}, **extra})
+    job = client.get(f"/api/v1/jobs/{r.json()['job_id']}").json()
+    assert (job["status"], job["result"]["resolution"]) == ("completed", "256x192"), job
--- a/tests/test_gradio_handlers.py
+++ b/tests/test_gradio_handlers.py
@@ -3435,3 +3435,12 @@
     assert LABELS["en"]["accel_warn_pi_h3"] == (
         "<strong>pi-H3 is not recommended when using Turbo LoRA or Turbo models.</strong> "
         "Generation is faster, but video quality is reduced.")
+
+
+@pytest.mark.parametrize("status", ["failed", "cancelled"])
+def test_poll_loop_stops_on_a_failed_or_cancelled_job_with_its_error(monkeypatch, status):
+    from gradio_ui import handlers
+
+    monkeypatch.setattr(handlers.time, "sleep", lambda s: None)
+    api = _make_client(lambda request: httpx.Response(200, json={"status": status, "error": "X: boom"}))
+    assert list(handlers._poll_job_until_done(api, "j1", "en")) == [(f"{status}: X: boom", "j1", None)]
--- a/tests/test_gradio_ltx_batch_i2v.py
+++ b/tests/test_gradio_ltx_batch_i2v.py
@@ -317,9 +317,9 @@
     """BATCH_A2V_I2V_MODE §2.5 (useBatchForm.ts: the lowest frame position's
     card; batch.row_image_strength)."""
     assert row_image_strength_for(_form()) == 0.8
-    keyframes = [(True, "k9.png", 9, 0.5), (True, "k3.png", 3, 0.3),
+    keyframes = [(True, "a9.png", 9, 0.5), (True, "k3.png", 3, 0.3),
                  (False, "off.png", 0, 0.1), (True, None, 0, 0.2)]
-    assert shared_keyframes(keyframes) == [("k9.png", 9, 0.5), ("k3.png", 3, 0.3)]
+    assert shared_keyframes(keyframes) == [("a9.png", 9, 0.5), ("k3.png", 3, 0.3)]
     assert row_image_strength_for(_form(keyframes=keyframes)) == 0.3
     # MiniMax H3 takes no keyframe strength.
     assert row_image_strength_for(_form(keyframes=keyframes, scope=H3_SCOPE)) is None
--- a/tests/test_ltx25_adapter.py
+++ b/tests/test_ltx25_adapter.py
@@ -3045,3 +3045,11 @@
     runner.config.model.backend = "real"
     assert runner.is_mock is False and runner.worker_sage_available is None
     assert PipelineManager._sage_available(types.SimpleNamespace(runner=runner)) is True
+
+
+@pytest.mark.parametrize("on", [True, False])
+def test_2_3_child_env_carries_the_two_low_vram_switches(ltx25_paths, tmp_path, on):
+    cfg, _paths, descriptor = ltx25_paths
+    cfg.vram.te_offload_text_encoder = cfg.vram.dit_cpu_load = on
+    env = ltx23._RealBackend(cfg, build_low_vram_settings(cfg), descriptor)._build_child_env(tmp_path)
+    assert (env["LTX_TE_OFFLOAD"], env["LTX_DIT_CPU_LOAD"]) == (("1", "1") if on else ("0", "0"))
```

## いまも守られていない主な場所（「消す」とは無関係）

外の試験まで流して、誰も落ちなかった 190 件の多い順。

- `services/engines/ltx/adapter.py`: モックの `generate_chain` 24、`_build_child_env` 18、モックの `_render_frames` 13
- `gradio_ui/handlers.py`: `_poll_job_until_done` 12、`generate` 8
- `services/engines/ltx25/adapter.py`: `_build_child_env` 8、`generate` 6
- `api/generate_chain.py`: `generate_chain` 7（同じ LoRA をまとめる 170 行など）
- `gradio_ui/ui.py`: `dispatch` 7

利用者に関わるもの: `suggest_frames_for_audio` に渡す値を取り違えても気づかない（`handlers.py` 300 行 M0992、`batch.py` 1050 行 M0969）。

## 限界

- **壊していない場所**: 画面の配置・ラベル・大きさ、案内の文、多言語の文、見た目の指定、ログの行。これらを見る「消す」試験の力は測っていない。型の指定は 13 か所だけ。
- **一度も落ちなかった「消す」試験**が残っている。上の文や見た目を見る試験が多く、「何も守っていない」とは言えない。
- **11 本の試験が通らない行**は測っていない（12 ファイルの壊し方の候補 15,817 のうち 4,195）。残りの候補も、流したのは一部だけ。
- **本物のワーカーと GPU** は動かしていない。`engine/`、`engine25/`、`engineh3/` の中の計算は対象外。
- **外の試験**: 最初の 1 件が落ちたところで止めた。「どの外の試験が守るか」は 1 件だけの記録。クラスの直下の行は、名前の出てくる試験のファイルに絞って流した。
- **(う) のうち 394 件**は、外の試験を流していない。
- **対応表の行**の多くは、11 本のうち速い 5 本と外の試験だけで測った。(う) に入れた行でも、残りの 6 本が落ちる場合がある。

外の試験に守りを頼っている壊し方が 317 件ある。次のファイルを後で減らすときは、測り直しが要る（件数の多い順）。

`test_join_api`、`test_engine_h3_adapter`、`test_end_source_chain`、`test_chain_reference`、`test_gradio_h3_scope`、`test_video_io`、`test_v2v_chain`、`test_a2v_chain`、`test_outpaint_api`、`test_gradio_ltx_comfort`、`test_gradio_presets`、`test_gradio_ltx_chain`

## まとめた後の試験を同じ壊し方で測る

`tool/env.sh` を読み込んでから流す。`<新>` は、新しい試験を `tests/` の下に置いたフォルダ。試験のファイルの名前が変わったら、`tool/tests11.txt` の代わりに新しい一覧を渡す。

```bash
source tool/env.sh; cd "$CUT/base"
# 1. 新しい試験が通る行を記録する
"$PY" "$CUT/tool/runner.py" cover --base "$CUT/base" --work "$CUT/work" --overlay "<新>" \
  --tests "$CUT/tool/tests11.txt" --targets "$CUT/tool/targets_all.txt" \
  --out "$CUT/out/cover_new.json" --result "$CUT/out/base_new.json" --workers 4
# 2. 同じ壊し方で流す（all_mutants.json は 2,149 通りと、何も壊さない版 10 通り。mutants2.json なら 475 通り）
"$PY" "$CUT/tool/runner.py" run --base "$CUT/base" --work "$CUT/work" --overlay "<新>" \
  --mutants "$CUT/out/all_mutants.json" --cover "$CUT/out/cover_new.json" \
  --tests "$CUT/tool/tests11.txt" --dur "$CUT/out/base_new.json" \
  --out "$CUT/out/results_new.jsonl" --workers 10 --warm --reuse
# 3. 前は落ちて、新しい側では誰も落ちない壊し方を挙げる
"$PY" "$CUT/tool/compare.py" "$CUT/out/results.jsonl" "$CUT/out/results_new.jsonl" "$CUT/out/all_mutants.json"
```

- 足す試験 (2) と (4) は 11 本の外のファイルにある。測るときは `tests/test_gradio_ltx_batch_i2v.py` と `tests/test_chain.py` を一覧に加える。
- 3 で挙がった番号は、`mutants.tsv` の「落ちた外の試験」と「判断」を先に見る。外の試験が守るもの 317 件と、上で消したままでよいとしたものも挙がる。
- 比べ方そのものは、「消す」だけを外した試験で確かめた（474 通り。前は 319 件、外した後は 267 件で落ち、差の 52 件は `mutants.tsv` の分類とすべて一致）。
- `tool/strip.py` は、`merged.json` の「消す」を外した試験のファイルを作る。壊し方の種は 321・322・323。

## 置いたもの

- `mutants.tsv`: 壊した版の一覧（分類、落ちた試験、判断）
- `tool/`: 台本
- `out/`: 通った行の記録、壊し方、結果
- `base/`: 壊していない写し
