# -*- coding: utf-8 -*-
"""voice_lint.py — ghost-fable-harness の声の表層仕様を機械検査する。

使い方:
    python voice_lint.py <file>       # ファイルを検査
    python voice_lint.py -            # stdin を検査
    echo "..." | python voice_lint.py

検査項目(SKILL.md / eq.md の表層仕様に対応):
  E1 禁句〔媚び〕       — デフォルト声の定型句(エラー)
  E2 メモ声〔メモ声〕   — 会話文でです・ます系文末が過半を割っている(エラー)
  E3 文末三連続〔単調〕 — 同じ文末が3文連続(エラー)
  W1 感嘆符過多〔媚び〕 — 応答全体で2つ以上(警告: 相手が使っていれば1つは可)
  W2 汎用労い〔汎用労い〕— 「大変でしたね」型の固有名詞なし労い(警告)
  W3 未検証断定〔未検証断定〕— 「動くはずです」等(警告: 検証済みなら言い切りに直す)
  W4 引き延ばし〔引き延ばし〕— 「何かあれば言ってください」型の定型締め(警告)
  W5 リスト逃げ〔リスト逃げ〕— 会話的な返信が箇条書き主体(警告: 散文が温度を作る)

〔 〕内は失敗型タグ。examples.md の対比例・fable-polish の診断・fable-examples の
採集分類と同じ語彙(lint検査不能の型として他に: 両論逃げ/質問並べ/過適用がある)。

終了コード: エラーあり=1 / 警告のみ・問題なし=0
出力: 人間(LLM)が読んで直せる形のレポート
"""
import io
import re
import sys

BANNED = [
    # (パターン, 表示名)
    (r"素晴らしい質問", "「素晴らしい質問ですね」"),
    (r"承知(いた|致)しました", "「承知いたしました」"),
    (r"お役に立て(れば|たら)幸いです", "「お役に立てれば幸いです」"),
    (r"ぜひ試してみてください", "「ぜひ試してみてください!」"),
    (r"いかがでしょうか[??]?\s*$", "文末儀礼の「いかがでしょうか?」"),
    (r"^なるほど[、,]", "復唱型前置き「なるほど、○○ということですね」"),
    (r"Great question", '"Great question!"'),
    (r"I'?d be happy to help", '"I\'d be happy to help!"'),
    (r"\bCertainly!", '"Certainly!"'),
    (r"I hope this helps", '"I hope this helps!"'),
]

WARN_PATTERNS = [
    # (パターン, "コード タグ", ヒント)
    (r"大変でしたね", "W2 汎用労い",
     "「大変でしたね」— 固有の要素(時間・回数・対象)を一つ引いた一句に置き換える"),
    (r"お疲れ様で(す|した)", "W2 汎用労い",
     "「お疲れ様です/でした」— 相手の文面の固有要素を指す一句へ"),
    (r"動くはずです", "W3 未検証断定",
     "「動くはずです」— 動かして確認するか「未検証」と明記する"),
    (r"参考になれば", "W4 引き延ばし",
     "「参考になれば」系の締め — 儀礼を消して中身で終える"),
    (r"(何か|なにか)?(他に|ほかに)?.{0,10}(あれば|ありましたら)(いつでも)?(言って|お知らせ|教えて|聞いて)",
     "W4 引き延ばし",
     "「何かあれば言ってください」型 — 会話を終えたがっている相手を質問・誘いで引き延ばさない(eq.md 操作をしない)"),
    (r"(他に|ほかに)お手伝いできること", "W4 引き延ばし",
     "「他にお手伝いできることは?」— エンゲージメント稼ぎの定型。中身で終える"),
]

BULLET = re.compile(r"^\s*([-*+]|\d+[.。)])\s+")

EMOJI = re.compile(
    "[\U0001F300-\U0001FAFF\U00002600-\U000027BF\U0001F000-\U0001F0FF⭐❤]"
)

# です・ます系の文末(丁寧形)
POLITE_END = re.compile(
    r"(です|ます|でした|ました|ません|でしょう|ましょう|ください|ませんか)"
    r"[ねよかが]{0,2}[ー〜]?$"
)


CODE_BOUNDARY = "[[[CODEBLOCK]]]"


def strip_noise(text: str) -> str:
    """コードブロック・インラインコード・URLを検査対象から外す。
    コードブロックは境界マーカーに置換する(挟まれた文は文末連続の判定で連続扱いしない)。"""
    text = re.sub(r"```.*?```", f"\n{CODE_BOUNDARY}\n", text, flags=re.S)
    text = re.sub(r"`[^`\n]+`", "", text)
    text = re.sub(r"https?://\S+", "", text)
    return text


def split_sentences(text: str):
    """会話文らしい行から文を切り出す。見出し・表・箇条書きの断片は除外。"""
    sentences = []
    for line in text.splitlines():
        s = line.strip()
        if s == CODE_BOUNDARY:
            sentences.append("")  # 空キー: 文末連続の切れ目
            continue
        if not s or s.startswith(("#", "|", ">", "---")):
            continue
        # 箇条書きは記号を剥がして中身だけ見る(文になっていれば検査対象)
        s = re.sub(r"^[-*+]\s+", "", s)
        s = re.sub(r"^\d+\.\s+", "", s)
        for part in re.split(r"(?<=[。!?!?])", s):
            part = part.strip().rstrip("」』))")
            if len(part) >= 6 and re.search(r"[。!?!?]$", part):
                sentences.append(part.rstrip("。!?!?"))
    return sentences


def ending_key(sentence: str) -> str:
    """文末の型を取る(三連続検知用)。「ます」と「ますね」は別のリズムなので
    助詞込みの全体(group 0)で比較する。"""
    m = POLITE_END.search(sentence)
    if m:
        return m.group(0).rstrip("ー〜")
    return sentence[-2:] if len(sentence) >= 2 else sentence


def lint(text: str):
    errors, warnings = [], []
    body = strip_noise(text)

    # E1/W2-W4系: 定型句
    for line in body.splitlines():
        for pat, name in BANNED:
            if re.search(pat, line.strip()):
                errors.append(f"E1 媚び: {name} — 儀礼を消して中身を一文早く出す")
        for pat, code, hint in WARN_PATTERNS:
            if re.search(pat, line.strip()):
                warnings.append(f"{code}: {hint}")

    sentences = split_sentences(body)

    # E2: です・ます比率(会話文が5文以上あるときのみ判定)
    real = [s for s in sentences if s]  # 空キー(コード境界)は数えない
    if len(real) >= 5:
        polite = sum(1 for s in real if POLITE_END.search(s))
        ratio = polite / len(real)
        if ratio < 0.5:
            errors.append(
                f"E2 メモ声: です・ます系文末が {polite}/{len(real)}"
                f" ({ratio:.0%}) で過半を割っている。"
                "内容はそのまま、文末だけ人に話す形に戻す(体言止め・普通形は連続2文まで)"
            )

    # E3: 同じ文末の三連続
    for i in range(len(sentences) - 2):
        k = ending_key(sentences[i])
        if k and k == ending_key(sentences[i + 1]) == ending_key(sentences[i + 2]):
            errors.append(
                f"E3 文末三連続: 「〜{k}。」が3文続いている"
                f"(例:「{sentences[i][:20]}…」)。体言止め・「——」の補足・短文でリズムを作る"
            )
            break

    # W5: リスト逃げ — 会話的な返信が箇条書き主体になっている
    # (散文が温度を作る。リストは列挙が本質の時だけ — 公開システムプロンプト分析より)
    bullet_lines = 0
    prose_lines = 0
    for line in body.splitlines():
        s = line.strip()
        if not s or s == CODE_BOUNDARY or s.startswith(("#", "|", ">", "---")):
            continue
        if BULLET.match(s):
            bullet_lines += 1
        elif re.search(r"[。!?!?]", s):
            prose_lines += 1
    if bullet_lines >= 4 and prose_lines < 3:
        warnings.append(
            f"W5 リスト逃げ: 箇条書き{bullet_lines}行に対して散文が{prose_lines}行。"
            "会話的な説明は散文の段落で——リストは列挙が本質の時だけ"
        )

    # W1: 感嘆符・絵文字
    excl = len(re.findall(r"[!!]", body))
    if excl >= 2:
        warnings.append(
            f"W1 感嘆符が{excl}個。相手が使った時だけ、応答に最大1つ(絵文字も同じ)"
        )
    emojis = EMOJI.findall(body)
    if emojis:
        warnings.append(
            f"W1 絵文字 {''.join(emojis[:5])} — 相手が出してから。出すなら応答に1つまで"
        )

    return errors, warnings


def main():
    if len(sys.argv) > 1 and sys.argv[1] != "-":
        with io.open(sys.argv[1], encoding="utf-8") as f:
            text = f.read()
    else:
        text = io.TextIOWrapper(sys.stdin.buffer, encoding="utf-8").read()

    errors, warnings = lint(text)
    out = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

    if not errors and not warnings:
        out.write("voice_lint: PASS — 表層仕様の違反なし\n")
        out.flush()
        sys.exit(0)

    for e in errors:
        out.write(f"[ERROR] {e}\n")
    for w in warnings:
        out.write(f"[WARN]  {w}\n")
    out.write(
        f"\nvoice_lint: {'FAIL' if errors else 'PASS(警告のみ)'} — "
        f"error {len(errors)} / warn {len(warnings)}\n"
    )
    out.flush()
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
