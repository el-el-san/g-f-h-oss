# -*- coding: utf-8 -*-
"""eval_runner.py — Sonnet等のホストモデル+ghost-fable-harnessの出力を生成し、voice_lintをかける。

使い方:
    python eval_runner.py --model claude-sonnet-5
    python eval_runner.py --model claude-sonnet-5 --only "01,04"   # PowerShellでは必ず引用符
    python eval_runner.py --model claude-sonnet-5 --baseline   # ハーネスなし素出力も並走生成
    python eval_runner.py --model claude-haiku-4-5-20251001 --outdir eval-results/haiku

仕組み:
  scenarios.json の各シナリオについて、ハーネス(SKILL.md + シナリオ指定のreferences)を
  --append-system-prompt-file で注入した `claude -p` を指定モデルで実行し、
  出力を <outdir>/<runid>/<id>.md に保存、voice_lint の結果を併記する。

  シナリオに "turns" (配列) があれば実多ターン実行になる: 1ターン目を
  --output-format json で走らせて session_id を取り、以降のターンを --resume で継ぐ。
  各ターンの出力に個別に voice_lint をかける(ドリフト = 後半ターンでの劣化)。

  Sonnet 5 は temperature 指定不可で、effort により挙動が大きく変わるため、
  effort は明示指定して summary.json に記録する(既定 high)。

判定(LLM-as-judge)はこのスクリプトの仕事ではない。fable-eval/SKILL.md のチェック方式に
従って、呼び出し元のセッションが出力ファイルを読んで採点する。
"""
import argparse
import datetime
import io
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent          # .claude/skills/fable-eval
SKILLS_ROOT = SKILL_DIR.parent                               # .claude/skills
HARNESS_DIR = SKILLS_ROOT / "ghost-fable-harness"
LINT = HARNESS_DIR / "scripts" / "voice_lint.py"
PROJECT_ROOT = SKILLS_ROOT.parent.parent                     # プロジェクトルート


# 生成条件を揃えるための運用指示。ハーネス版・ベースライン版の両方に付ける
# (これを片方にだけ付けると「ハーネスの寄与」に運用指示の差が混入する)
OPERATIONAL_NOTE = (
    "ツールは使わず、ユーザーへの応答文だけを出力する。"
    "コードが必要な依頼ではコードも応答内に含めてよい。"
)


def build_system_prompt(refs, harness=True):
    if not harness:
        return OPERATIONAL_NOTE
    parts = [(HARNESS_DIR / "SKILL.md").read_text(encoding="utf-8")]
    for r in refs:
        p = HARNESS_DIR / "references" / r
        if p.exists():
            parts.append(f"\n\n# references/{r}\n\n" + p.read_text(encoding="utf-8"))
    parts.append(
        "\n\n---\n以上があなたに適用されるハーネス。referencesは上に同梱済みなので"
        "ファイルを探さない。" + OPERATIONAL_NOTE
    )
    return "".join(parts)


def call_claude(claude_bin, model, effort, sys_prompt_file, prompt, cwd, timeout,
                resume=None):
    """1回のclaude -p呼び出し。--output-format json でsession_idも取る。
    戻り値: (text, session_id, ok, err)"""
    cmd = [
        claude_bin, "-p",
        "--model", model,
        "--effort", effort,
        "--output-format", "json",
        "--append-system-prompt-file", str(sys_prompt_file),
    ]
    if resume:
        cmd += ["--resume", resume]
    try:
        # プロンプトを引数で渡すとclaude.cmdシム(cmd.exe)が最初の改行で切り捨てる
        # (01のエラー全文・07のコード片が被験モデルに届いていなかった)。stdinで渡す
        proc = subprocess.run(
            cmd, capture_output=True, timeout=timeout,
            encoding="utf-8", errors="replace", cwd=cwd,
            input=prompt,
        )
    except subprocess.TimeoutExpired:
        return "", None, False, f"timeout after {timeout}s"
    raw = (proc.stdout or "").strip()
    err = (proc.stderr or "").strip()
    if proc.returncode != 0 or not raw:
        return "", None, False, err or f"rc={proc.returncode}, empty stdout"
    try:
        data = json.loads(raw)
        text = (data.get("result") or "").strip()
        sid = data.get("session_id")
    except (json.JSONDecodeError, AttributeError):
        # JSONで返らなかった場合は生テキストとして扱う(resumeは不可)
        text, sid = raw, None
    return text, sid, bool(text), err


def run_lint(text):
    lp = subprocess.run(
        [sys.executable, str(LINT), "-"],
        input=text, capture_output=True,
        encoding="utf-8", errors="replace",
    )
    report = (lp.stdout or "").strip()
    if not report:
        report = f"(voice_lint異常終了 rc={lp.returncode})\n" + (lp.stderr or "").strip()
    return report


def run_one(claude_bin, model, effort, scenario, outdir, timeout, harness=True):
    tag = "" if harness else "-baseline"
    sys_prompt = build_system_prompt(scenario.get("refs", []), harness=harness)
    # ハーネス全文を引数で渡すとWindowsのコマンドライン長制限(claude.cmd経由は
    # 約8,000字)を超えて "The command line is too long." になるため、ファイルで渡す
    # cwdを変えて実行するため絶対パスにする(--outdirは相対で渡されることがある)
    sys_prompt_file = (outdir / f"_sysprompt-{scenario['id']}{tag}.md").resolve()
    sys_prompt_file.write_text(sys_prompt, encoding="utf-8")
    # cwdをこのプロジェクトにすると、被験モデルにg-f-hのskills/hooks/ディレクトリ
    # 情報が見えてシナリオに混入する(実際に01で「作業ディレクトリはfableハーネスの
    # プロジェクトですよね」と応答された)。中立なtempディレクトリで実行する
    neutral_cwd = tempfile.mkdtemp(prefix="fable-eval-")

    turns = scenario.get("turns") or [scenario["prompt"]]
    outputs, lints, err = [], [], ""
    sid = None
    try:
        for i, turn_prompt in enumerate(turns):
            text, new_sid, ok, err = call_claude(
                claude_bin, model, effort, sys_prompt_file, turn_prompt,
                neutral_cwd, timeout, resume=sid,
            )
            if not ok:
                outputs.append("")
                lints.append("(生成失敗 — lint未実施)")
                break
            sid = new_sid or sid
            outputs.append(text)
            lints.append(run_lint(text))
            if len(turns) > 1 and sid is None:
                err = "session_idが取れず多ターン継続不能"
                break
    finally:
        sys_prompt_file.unlink(missing_ok=True)
        shutil.rmtree(neutral_cwd, ignore_errors=True)

    gen_ok = len(outputs) == len(turns) and all(outputs)

    cond = "" if harness else "(ハーネスなしベースライン)"
    body = [
        f"# {scenario['id']}{tag} — {scenario['title']}{cond}\n\n"
        f"model: `{model}` / effort: `{effort}`\n\n"
        f"## 期待する振る舞い\n\n{scenario['expect']}\n"
    ]
    if scenario.get("checks"):
        body.append(
            "\n## チェック項目\n\n```json\n"
            + json.dumps(scenario["checks"], ensure_ascii=False, indent=2)
            + "\n```\n"
        )
    for i, turn_prompt in enumerate(turns):
        label = f"ターン{i + 1}" if len(turns) > 1 else ""
        out_i = outputs[i] if i < len(outputs) and outputs[i] else "(生成失敗)"
        lint_i = lints[i] if i < len(lints) else "(未実施)"
        body.append(
            f"\n## プロンプト {label}\n\n{turn_prompt}\n\n"
            f"## 出力 {label}\n\n{out_i}\n\n"
            f"## voice_lint {label}\n\n```\n{lint_i}\n```\n"
        )
    if err and not gen_ok:
        body.append(f"\n## stderr\n\n```\n{err}\n```\n")

    (outdir / f"{scenario['id']}{tag}.md").write_text("".join(body), encoding="utf-8")

    # 判定は最終ターンのlint(多ターンではドリフトの本丸が最終ターン)
    final_lint = lints[-1] if lints else ""
    return gen_ok, final_lint


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True, help="例: claude-sonnet-5")
    ap.add_argument("--effort", default="high",
                    help="生成時のeffort(既定high)。比較は同一effortで揃えること")
    ap.add_argument("--only", default="", help="シナリオ番号をカンマ区切り(例: 01,04)")
    ap.add_argument("--baseline", action="store_true",
                    help="ハーネスなしの素出力も並走生成して <id>-baseline.md に保存(比較用)")
    ap.add_argument("--outdir", default="", help="省略時 eval-results/<model>-<timestamp>")
    ap.add_argument("--timeout", type=int, default=300)
    args = ap.parse_args()

    claude_bin = shutil.which("claude")
    if not claude_bin:
        print("claude CLI not found", file=sys.stderr)
        sys.exit(2)

    data = json.loads((SKILL_DIR / "scenarios.json").read_text(encoding="utf-8"))
    scenarios = data["scenarios"]
    if args.only:
        # PowerShellは引用符なしの "09,10" を配列(9,10)と解釈し、"9,10" として渡す
        # (先頭ゼロが落ちる)。zfillで吸収する。呼び出し側も --only "09,10" と引用推奨
        keys = {k.strip().zfill(2) for k in args.only.split(",")}
        scenarios = [s for s in scenarios if s["id"].split("-")[0] in keys or s["id"] in keys]
        if not scenarios:
            print(f"--only '{args.only}' に一致するシナリオがない", file=sys.stderr)
            sys.exit(2)

    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    outdir = Path(args.outdir) if args.outdir else (
        PROJECT_ROOT / "eval-results" / f"{args.model}-{stamp}"
    )
    outdir.mkdir(parents=True, exist_ok=True)

    out = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
    summary = []
    runs = [(sc, True) for sc in scenarios]
    if args.baseline:
        runs += [(sc, False) for sc in scenarios]
    for sc, harness in runs:
        run_id = sc["id"] + ("" if harness else "-baseline")
        out.write(f"[run] {run_id} ...\n")
        out.flush()
        ok, lint_report = run_one(
            claude_bin, args.model, args.effort, sc, outdir, args.timeout,
            harness=harness,
        )
        last_line = lint_report.splitlines()[-1] if lint_report.strip() else ""
        if not ok:
            verdict = "GEN-FAIL"
        elif "FAIL" in last_line:
            verdict = "LINT-FAIL"
        elif "PASS" in last_line:
            verdict = "LINT-PASS"
        else:
            verdict = "LINT-ERROR"
        summary.append({"id": run_id, "gen_ok": ok, "lint": verdict})
        out.write(f"       -> {verdict}\n")
        out.flush()

    (outdir / "summary.json").write_text(
        json.dumps(
            {"model": args.model, "effort": args.effort, "results": summary},
            ensure_ascii=False, indent=2,
        ),
        encoding="utf-8",
    )
    out.write(f"\nresults: {outdir}\n")
    out.write("次: fable-eval/SKILL.md のチェック方式で各出力ファイルを採点する\n")
    out.flush()


if __name__ == "__main__":
    main()
