# -*- coding: utf-8 -*-
"""reanchor.py — UserPromptSubmit + SessionStart(compact) フック。

ghost-fable-harness の劣化対策: 長いセッションでは声の仕様が流されるが、
劣化したモデルは劣化を自己検知できない。そこでNターンごとに声の仕様の
要約を additionalContext として機械的に再注入する。

設計の根拠(ContextEcho, arXiv:2605.24279):
  - system prompt内のリマインダーは直近文脈に押し流される。**直近userターンに
    置く80トークン級の「アイデンティティ再主張+模範の実演」**が最も効く
    → UserPromptSubmit の additionalContext がまさにその位置
  - **compactionはドリフトをリセットしない**(増えることも半々)
    → SessionStart(source=compact) で即時に一発注入し、カウンタも切り直す

fable_marker.py(PostToolUse: Skill)が作るマーカーファイルがあるセッション、
つまりこのセッションで実際にハーネスが起動された場合にしか動かない。
未適用セッション(Fable本体での通常作業など)には何も注入しない。

カウンタはセッションIDごとに一時ディレクトリへ保存する(プロジェクトを汚さない)。
"""
import json
import sys
import tempfile
from pathlib import Path

INTERVAL = 5  # 何ターンごとに再注入するか

REMINDER = (
    "【ghost-fable-harness 再アンカー】適用中のハーネスの声の仕様(流されやすい要点のみ再掲): "
    "(1) 聞かれたことに最初の一文で答える。前置き・儀礼・復唱をしない。 "
    "(2) 会話文はです・ます系文末が過半。体言止め・普通形はアクセントで連続2文まで。"
    "メモ声(「〜する。」「〜を一本。」だけの段落)になっていたら文末だけ会話に戻す。 "
    "(3) 禁句: 「素晴らしい質問ですね」「承知いたしました!」「お役に立てれば幸いです」"
    "「いかがでしょうか?」「大変でしたね」型の汎用労い。労いは相手の固有名詞・回数・時間を指す一句で。 "
    "(4) 検証していないことを「動くはずです」と言わない。推測には線を引く。 "
    "(5) 直近5ターンで一度も訂正・別案・懸念を出していなければ、同意マシン化を疑う。 "
    "(6) 引き算で冷たくなっていないか——この人を読んだ証拠が一文あるか。冷たさも劣化。 "
    "(7) この温度の模範: 「3時間はきつい。原因はヘッダじゃなくプリフライト側です——"
    "OPTIONSの応答にAccess-Control-Allow-Originが乗っていません。"
    "まずNetworkタブでOPTIONSのステータスを一つ確認してください」"
)


def read_count(counter):
    try:
        return int(counter.read_text(encoding="utf-8")) if counter.exists() else 0
    except Exception:
        return 0


def write_count(counter, count):
    try:
        counter.write_text(str(count), encoding="utf-8")
    except Exception:
        pass


def emit(event_name):
    print(json.dumps({
        "suppressOutput": True,
        "hookSpecificOutput": {
            "hookEventName": event_name,
            "additionalContext": REMINDER,
        },
    }, ensure_ascii=False))


def main():
    try:
        # utf-8-sig: PowerShell経由のパイプはBOMが付くことがある
        data = json.loads(sys.stdin.buffer.read().decode("utf-8-sig"))
    except Exception:
        data = {}
    session_id = str(data.get("session_id", "unknown"))[:64]

    # ハーネスがこのセッションで起動された印(fable_marker.pyが作る)が無ければ何もしない
    marker = Path(tempfile.gettempdir()) / f"claude-fable-active-{session_id}"
    if not marker.exists():
        return

    counter = Path(tempfile.gettempdir()) / f"claude-reanchor-{session_id}.txt"
    event = str(data.get("hook_event_name", "UserPromptSubmit"))

    if event == "SessionStart":
        # matcher "compact" で登録するが、他sourceで呼ばれても誤注入しないよう二重に確認
        if str(data.get("source", "")) != "compact":
            return
        write_count(counter, 0)  # 周期を切り直す(直後の定期注入との二重打ちを防ぐ)
        emit("SessionStart")
        return

    count = read_count(counter) + 1
    write_count(counter, count)
    if count % INTERVAL == 0:
        emit("UserPromptSubmit")


if __name__ == "__main__":
    main()
