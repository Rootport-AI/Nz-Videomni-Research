# Nz-Videomni-Research

[Nz-Videomni](https://github.com/Rootport-AI/Nz-Videomni)（以下「本体」）の開発で行った実験の記録と、役目を終えた文書の保管庫です。**動画を生成したいだけなら、ここは要りません。** 本体だけで動きます。

## 入っているもの

- [`Docs/Outputs-archive/`](Docs/Outputs-archive/): 実験と計測の記録（結果・台本・画像）。1 回の実験が 1 つのフォルダです。
- そのほかの文書: 作業が終わった指示書と、調査の文書。書いた当時の内容なので、いまの仕様は本体の文書を見てください。

## リンクの読み方

どのファイルも、本体にあったときと同じパスに置いてあります。文書の中のリンクやパスがここに無いときは、[本体の版 a724b5fa](https://github.com/Rootport-AI/Nz-Videomni/tree/a724b5fa1b9c3e4de3162bece255b1607e9ebe84) の同じパスを見てください。

本体から写すときに、次の 2 つを除きました。

- `logs` という名前のフォルダにあった 22 ファイルは、写していません。
- 起動中のアプリの一覧と名前は、伏せました。伏せた場所には、そのことを書いてあります。

## 台本の動かし方

台本の多くは、本体のリポジトリの中に置いて動かす前提で書かれていて、ここでは動きません。本体の `outputs/<回の名前>/` か `Docs/Outputs-archive/<回の名前>/` に写して使います。どちらに置くかは台本ごとに違うので、回の README か、台本の先頭でリポジトリの場所を決めている行を見てください。場所を直に書いてある台本は、その行を書き換えます。

## 新しい実験の入れ方

1. 実験は本体の `outputs/` で行います。
2. 本体の文書の根拠にするときに、ここの `Docs/Outputs-archive/<回の名前>/` へ写します。動画とログは入れません。写すものの基準は [`Docs/Outputs-archive/README.md`](Docs/Outputs-archive/README.md) にあります。
3. 個人情報が無いことを確かめてから、ここを先に、本体を後にプッシュします。

## ライセンス

本体と同じ [Apache-2.0](LICENSE) です。第三者のコードの写しは、元のライセンスに従います（いまあるのは、`h3-gate1` と `h3-gate2` の `oracle/diffsynth_h3/pipeline_coords.py`。[DiffSynth-Studio](https://github.com/modelscope/DiffSynth-Studio) の一部で、Apache-2.0）。
