# -*- coding: utf-8 -*-
"""fable_marker.py — PostToolUseフック(matcher: Skill)。

ghost-fable-harness がこのセッションで実際に起動された時だけ、
セッションIDつきのマーカーファイルを一時ディレクトリに作る。
reanchor.py はこのマーカーがあるセッションにしか再注入しない。

これにより、ハーネス未適用のセッション(Fable本体での通常作業など)には
再アンカー文が一切注入されないことが保証される。
"""
import json
import sys
import tempfile
from pathlib import Path

TARGET_SKILLS = {"ghost-fable-harness", "fable-polish"}


def main():
    try:
        # utf-8-sig: PowerShell経由のパイプはBOMが付くことがある
        data = json.loads(sys.stdin.buffer.read().decode("utf-8-sig"))
    except Exception:
        return
    if data.get("tool_name") != "Skill":
        return
    skill = str((data.get("tool_input") or {}).get("skill", ""))
    if skill not in TARGET_SKILLS:
        return
    session_id = str(data.get("session_id", "unknown"))[:64]
    marker = Path(tempfile.gettempdir()) / f"claude-fable-active-{session_id}"
    try:
        marker.write_text("1", encoding="utf-8")
    except Exception:
        pass


if __name__ == "__main__":
    main()
