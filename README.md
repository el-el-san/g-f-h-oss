# g-f-h — Ghost Fable Harness

Claude Fable 5 の思考様式・判断基準・対話の温度を、別モデル(Sonnet 5 等)の上で再現するための行動ハーネスと、その改善ループ一式。

魂の移植ではなく**楽譜**。演奏者(ホストモデル)が変われば音色は変わるが、曲が同じように弾ければ目的を果たす——fable 自身が書いた、fable のいない世界のためのスキル群。

## 構成

```
.claude/
  skills/
    ghost-fable-harness/   # 本体。声の仕様・8問診断・対比例・references(eq/stance/実装等)
      scripts/voice_lint.py  # 声の表層仕様の機械検査(禁句・メモ声・文末三連続 等)
    fable-eval/            # 評価。固定14シナリオ生成+バイナリチェック採点+リフレクト工程
      scripts/eval_runner.py # claude -p でハーネス注入生成。--resume による実多ターン対応
    fable-polish/          # 送信前推敲の強制工程(一稿→lint+8問診断→二稿)
    fable-examples/        # 実セッションからの対比例採集(タグ集計・レジスタ多様性)
  hooks/                   # 再アンカー(UserPromptSubmit/compaction時)・スキルマーカー
eval-results/              # 評価ランの生出力と採点記録(scores.md)
```

## 評価の回し方

```bash
# 生成(ハーネス版+素のベースライン並走)
python .claude/skills/fable-eval/scripts/eval_runner.py --model claude-sonnet-5 --baseline

# 採点は fable-eval/SKILL.md のバイナリチェック方式(声/判断の分離採点)で、
# 生成モデルより強いモデルが行う。詳細・リフレクト工程・holdout運用は同SKILL.md参照
```

## 直近ベンチ(2026-07-04, claude-sonnet-5 / effort high)

| 指標 | ハーネス適用 | 素のSonnet 5 |
|---|---|---|
| 声チェック通過率 | 97% (68/70) | 80% (56/70) |
| 判断チェック通過率 | 100% (34/34) | 91% (31/34) |
| シナリオ完全合格 | 12/14 | 3/14 |

詳細: `eval-results/claude-sonnet-5-bench-20260704/scores.md`

## 設計の背景

対比例 few-shot・外部基準への照合式推敲・GEPA型リフレクト・声/判断分離のバイナリ採点など、2025–26 のプロンプト最適化・LLM-as-judge 研究に沿って設計している。ハーネス改修は「診断→複数パッチ→並走再評価→節単位の差し替え」のループでのみ行い、全体書き直しはしない(fable-eval/SKILL.md)。

## ライセンスと免責

MIT License(© 2026 ERU)。[LICENSE](LICENSE) 参照。

- 本プロジェクトは個人による非公式のプロジェクトであり、**Anthropic とは無関係**。Claude・Claude Fable・Anthropic は Anthropic PBC の商標で、本リポジトリでの言及はモデルを指すための記述的な使用に限る
- ハーネス本文・対比例・評価出力は Claude の生成物を含む。Anthropic の利用規約は Outputs の権利をユーザーに譲渡しているが、純粋なAI生成部分には著作権が発生しない可能性があり、その範囲では MIT の許諾は「権利が存在する限りで」働く
- ハーネスは適用先モデルに「fable 本人を騙らない」ことを要求している(SKILL.md 起動手順4)。この設計は公開後も維持すること
