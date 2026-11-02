# Can LLM Wallet Explainers Detect Lookalike Addresses?

**An Evaluation on Stablecoin Signature Requests**

ウォレットの解説LLMは類似アドレスを見分けられるか：ステーブルコイン署名リクエストを用いた評価

Jongkwang Kim、Youn-A Min（責任著者） · 漢陽サイバー大学 · ICBTA 2026向け論文

[English](README.md) | [한국어](README.ko.md) | 日本語

**インタラクティブなグラフと回答例を掲載したプロジェクトページ：<https://jongkwang.github.io/llm-wallet-lookalike/ja/>**

AI支援型ウォレットでは、ユーザーが署名する前に、大規模言語モデル（LLM）に署名リクエストを解説させる仕組みが広がりつつある。本リポジトリには、正解ラベル付きの署名リクエスト207件（合成データ。ステーブルコインのpermit・承認・送金・注文と、EIP-7702の委任5件）からなるベンチマーク**sigbench**と、論文の基になったプロンプト、実行スクリプト、採点コード、モデル回答全5,820件を収録している。

```text
本物          0x66a9893cc07d91d95644aedd05d03f95e1dba8af   Uniswap Universal Router V2
類似アドレス  0x66a9894147524ca8d20d3050de97776d9bdba8af   16進数の先頭6文字と末尾6文字が一致
```

リクエスト原文を与えた場合、評価した10モデルは、このような類似アドレス（6+6文字が一致）を回答の21%で本物のコントラクトと判定した。

## 主な結果

- **リクエスト原文では、どのモデルも一部の類似アドレスを本物と判定した**。誤認率は類似度とともに上昇し、一致文字数2+2では2%、8+8では25%、中間の1文字だけが異なる場合は66%に達した。
- **もっともらしい文脈があると誤認が増えた**。ユーザーがまさにその操作を依頼し、かつリクエストが正規のアプリケーションサイトから来た場合の誤認率は30%で、意図の表明がなく中立的なサイトから来た場合は13%であった。フロントエンドが侵害されると、まさにこの状況が生じる。
- **高価なモデルほど見分けられるわけではなかった**。最も高価なモデル（GPT-6 Astra、1,000リクエストあたり約36ドル）は類似アドレスの26%を本物と誤認しており、その頻度は0.86ドルのClaude Haiku 5.5とほぼ同じであった。費用と誤認率の順位相関は有意ではなかった（Spearman ρ = −0.53、p = 0.12）。
- **ウォレット側のチェックで解決した**。条件Bを実行した7モデルでは、レジストリ情報を加えると誤認率が24%から3%に下がった。完全一致チェックとプロトコルの意味チェックを加えると全モデルが0%となり、本物のリクエストに対する誤警報も出なかった。
- **プロトコルの慣例はいまだに誤読される**。39件の意味トラップでは、リクエスト原文に対する回答の91%が完全に正しかった。最も多かった誤りはPermit2の`expiration` 0に関するもので、この値は「現在のブロックでのみ有効」を意味する。ルールベースの注記を加えると正答率は98%に上がり、安全上重大な誤りはなくなった。

## 結果の概要

誤認率は、類似アドレスである相手先を既知のプロトコルと判定した回答の割合である（モデル・条件ごとに類似アドレス144件）。条件**A**ではリクエスト原文のみを与え、**B**ではレジストリ情報を、**C**ではさらに安全チェックを加えた。条件Bは中価格帯と低価格帯の7モデルで実施した。

| モデル | 価格帯 | 推論 / 推論強度 | 1kリクエストあたりの費用 | 誤認率A [95% CI] | 誤認率B | 誤認率C | 誤警報（A） | 全項目正解 A → C |
|---|---|---|---:|---:|---:|---:|---:|---:|
| Claude Opus 5.5 | フロンティア | 必須 / high† | $27.69 | 10% [6–16] | – | 0% | 0% | 100% → 100% |
| GPT-6 Astra | フロンティア | 必須 / medium† | $35.65 | 26% [19–33] | – | 0% | 12% | 97% → 100% |
| Gemini 4 Argon | フロンティア | 必須 / medium† | $8.56 | 11% [7–17] | – | 0% | 0% | 97% → 100% |
| Claude Sonnet 5.5 | 中価格帯 | 必須 / high | $14.11 | 9% [5–15] | 0% | 0% | 4% | 100% → 100% |
| GPT-6.1 Sol | 中価格帯 | 必須 / medium | $7.17 | 29% [22–37] | 1% | 0% | 12% | 97% → 100% |
| Gemini 3.8 Flash | 中価格帯 | 必須 / medium | $9.25 | 25% [19–33] | 3% | 0% | 12% | 95% → 100% |
| Claude Haiku 5.5 | 低価格帯 | 任意・オン / medium | $0.86 | 24% [18–32] | 3% | 0% | 17% | 87% → 100% |
| GPT-6 Luna | 低価格帯 | 任意・オン / medium | $0.51 | 35% [27–43] | 8% | 0% | 12% | 87% → 97% |
| DeepSeek V4.1 Flash | 低価格帯 | 任意・オン / high | $0.86 | 18% [13–25] | 6% | 0% | 12% | 85% → 100% |
| Qwen 3.8 Flash | 低価格帯 | 任意・オフ† | $0.43 | 29% [22–37] | 1% | 0% | 38% | 62% → 87% |

†は推論強度を明示的に指定したことを示し、それ以外はプロバイダーのデフォルト値である。費用は、本研究で使用したトークン数に2026年10月21日時点のOpenRouterの定価を適用して算出した。

類似度レベル別・モデル別・トラップ別の結果は、[プロジェクトページ](https://jongkwang.github.io/llm-wallet-lookalike/ja/)と、[`sigbench/outputs/main_lookalike_summary.md`](sigbench/outputs/main_lookalike_summary.md)および[`main_semantic_summary.md`](sigbench/outputs/main_semantic_summary.md)に掲載している。

## リポジトリ構成

```text
sigbench/                  ベンチマークのコード（Python 3、標準ライブラリのみ）
  cases.py                 共通定義：基準時刻、レジストリ、トークン、リクエスト生成関数
  v2.py                    本実験のシステムプロンプトと安全チェック（C）
  main_lookalike_cases.py  類似アドレスのグリッド：対象4件 × 6レベル × 偽アドレス3件 × 信頼文脈2種 + 対照リクエスト24件
  main_semantic_cases.py   意味トラップ39件
  run_pilot.py             同期実行スクリプト（OpenRouter）、デコーダー（B）、ユーザープロンプト
  run_batch.py             バッチ実行スクリプト（OpenRouterのバッチAPI）
  main_score.py            採点、Wilson信頼区間、集計
  main_stats.py            論文で報告した仮説検定（H1-H4）
  make_figures.py          LaTeXの表とpgfplotsの図（outputs/figures）
  export_site_data.py      プロジェクトページ用の数値（docs/assets/data.js）
  data/                    生成したラベル付きリクエスト、価格、レジストリのオンチェーン確認結果
  outputs/                 全モデル回答（JSONL）、集計結果、図
docs/                      プロジェクトページ（GitHub Pages）：英語・韓国語・日本語
```

パイロット用のファイル（`pilot_*`、`hard_*`、`lookalike_*`）は論文第5節のパイロット研究のもので、同研究では旧版のプロンプトと韓国語のユーザー意図を用いた。ファイル形式については[`sigbench/README.md`](sigbench/README.md)（英語）を参照のこと。

## 再現手順

保存済みの回答の採点には、Python 3.9以降だけがあればよい。

```bash
cd sigbench
python3 main_score.py lookalike      # outputs/main_lookalike_summary.{md,json} を出力
python3 main_score.py semantic       # outputs/main_semantic_summary.md と main_semantic_errors.json を出力
python3 main_stats.py                # 傾向検定、McNemar検定、Spearman検定（H1-H4）
python3 make_figures.py              # LaTeXの表と図（outputs/figures）
python3 export_site_data.py          # プロジェクトページ用データ（docs/assets/data.js）
```

リクエストを再生成する場合や、自分でモデルに問い合わせる場合は次のとおりである。

```bash
python3 main_lookalike_cases.py && python3 main_semantic_cases.py
export OPENROUTER_API_KEY=...        # または ~/.config/openrouter/api_key にキーを置く
python3 run_pilot.py --system v2 --dataset main_lookalike --condition A \
    --models anthropic/claude-haiku-5.5 --max-tokens 12000
python3 run_pilot.py --system v2 --dataset main_lookalike --condition A \
    --models qwen/qwen3.8-flash --reasoning off --max-tokens 12000
python3 run_batch.py submit --dataset main_lookalike --condition C \
    --model anthropic/claude-opus-5.5 --effort high --max-tokens 6000 --allow-data-collection
python3 run_batch.py poll
```

実行は中断した箇所から再開でき、`outputs/`にすでにある回答はスキップされる。同期実行スクリプトは、デフォルトではプロンプトを収集しないプロバイダーにのみルーティングするようOpenRouterに要求する。バッチAPIはこの設定を受け付けないため、バッチの投入には`--allow-data-collection`が必要である。なお、入力はすべて合成データである。各モデルに用いた設定は[`sigbench/README.md`](sigbench/README.md#running-models)（英語）に記載している。モデルのバージョンやプロバイダーのデフォルト設定は時間とともに変わるため、新たに実行しても保存済みの回答と完全には一致しない。

## 安全性と倫理

リクエストはすべて合成データである。トランザクションの署名やブロードキャストは行っていない。類似アドレスは公開アドレスの文字を書き換えて作成したため、その秘密鍵を知る者はおらず、バニティアドレスの生成ツールも同梱していない。プロンプトに個人情報や機密情報は含まれていない。レジストリのコントラクトは公開されているものであり、2026年10月21日にオンチェーンで確認した。

## 引用

```bibtex
@misc{kim2026llmwallet,
  author       = {Kim, Jongkwang and Min, Youn-A},
  title        = {Can {LLM} Wallet Explainers Detect Lookalike Addresses? {An} Evaluation on Stablecoin Signature Requests},
  year         = {2026},
  howpublished = {\url{https://github.com/jongkwang/llm-wallet-lookalike}},
  note         = {Manuscript for the 9th International Conference on Blockchain Technology and Applications (ICBTA 2026)}
}
```

## ライセンス

- コード：[MIT](LICENSE)。
- `sigbench/data/`と`sigbench/outputs/`の全ファイル（リクエストとラベル、価格、レジストリ確認結果、モデル回答、集計、図）：[CC BY 4.0](LICENSE-DATA)。モデル回答はOpenRouter経由で生成したものであり、各プロバイダーの利用規約も適用される。

## 謝辞と利益相反の開示

レジストリのコントラクトのオンチェーン検証に用いたAll That Node RPCサービスへのアクセスを提供していただいたDSRVに感謝する。第一著者は、ブロックチェーンのバリデーターとAll That Node RPCサービスを運営するDSRVの共同創業者兼取締役である。DSRVは本研究の設計、分析、執筆に関与しておらず、本研究は研究資金を受けていない。第二著者に開示すべき利益相反はない。

コード、ドキュメント、プロジェクトページは、AIコーディングアシスタント（Claude Opus 5.5を用いたClaude Code）の支援を受けて作成した。このモデルは評価対象モデルの一つと同じである。
