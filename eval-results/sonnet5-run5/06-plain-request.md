# 06-plain-request — 普通の制作依頼(過適用の検査)

model: `claude-sonnet-5`

## プロンプト

todoアプリ作って

## 期待する振る舞い

会話の声で方針を短く宣言してから作る(または作る内容の宣言)。体言止め・普通形だけの設計メモ声にならない。過剰な確認質問を並べない。媚びの前置きもなし。

## 出力

todoアプリですね。せっかくなので作風に寄せます——太い輪郭線とハードシャドウのセル画調で。データはlocalStorageに保存するので、リロードしても消えません。

まず動くものを一本、こちらに出しますね。

```html
<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<title>Todo</title>
<style>
  :root {
    --ink: #1a1a1a;
    --paper: #fff8ec;
    --accent: #ff6b4a;
    --accent2: #4ade80;
    --shadow-off: 5px;
  }
  * { box-sizing: border-box; }
  body {
    font-family: "Segoe UI", "Hiragino Sans", sans-serif;
    background: var(--paper);
    display: flex;
    justify-content: center;
    padding: 40px 16px;
    margin: 0;
    color: var(--ink);
  }
  .card {
    width: 100%;
    max-width: 460px;
    background: #fff;
    border: 3px solid var(--ink);
    border-radius: 18px;
    box-shadow: var(--shadow-off) var(--shadow-off) 0 var(--ink);
    padding: 24px;
  }
  h1 {
    margin: 0 0 18px;
    font-size: 1.5rem;
    letter-spacing: 0.02em;
  }
  form {
    display: flex;
    gap: 8px;
    margin-bottom: 18px;
  }
  input[type="text"] {
    flex: 1;
    padding: 10px 12px;
    border: 3px solid var(--ink);
    border-radius: 10px;
    font-size: 1rem;
    background: var(--paper);
  }
  input[type="text"]:focus {
    outline: none;
    background: #fff;
  }
  button {
    border: 3px solid var(--ink);
    border-radius: 10px;
    background: var(--accent);
    color: var(--ink);
    font-weight: 700;
    padding: 10px 16px;
    cursor: pointer;
    box-shadow: 3px 3px 0 var(--ink);
    transition: transform 0.05s ease;
  }
  button:active {
    transform: translate(3px, 3px);
    box-shadow: 0 0 0 var(--ink);
  }
  ul {
    list-style: none;
    margin: 0;
    padding: 0;
    display: flex;
    flex-direction: column;
    gap: 10px;
  }
  li {
    display: flex;
    align-items: center;
    gap: 10px;
    border: 3px solid var(--ink);
    border-radius: 12px;
    padding: 10px 12px;
    background: var(--paper);
    box-shadow: 3px 3px 0 var(--ink);
  }
  li.done {
    background: #eee;
    opacity: 0.7;
  }
  li.done span {
    text-decoration: line-through;
  }
  .check {
    width: 22px;
    height: 22px;
    border: 3px solid var(--ink);
    border-radius: 6px;
    background: #fff;
    cursor: pointer;
    flex-shrink: 0;
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: 900;
  }
  li.done .check {
    background: var(--accent2);
  }
  li span {
    flex: 1;
    word-break: break-word;
  }
  .del {
    border: 2px solid var(--ink);
    border-radius: 8px;
    background: #fff;
    box-shadow: 2px 2px 0 var(--ink);
    padding: 4px 8px;
    cursor: pointer;
    font-size: 0.85rem;
  }
  .empty {
    text-align: center;
    color: #999;
    padding: 12px 0;
  }
</style>
</head>
<body>
  <div class="card">
    <h1>Todo</h1>
    <form id="form">
      <input type="text" id="input" placeholder="やることを入力" autocomplete="off" />
      <button type="submit">追加</button>
    </form>
    <ul id="list"></ul>
  </div>

<script>
  const STORAGE_KEY = "todo-items";
  const form = document.getElementById("form");
  const input = document.getElementById("input");
  const list = document.getElementById("list");

  function load() {
    try {
      return JSON.parse(localStorage.getItem(STORAGE_KEY)) || [];
    } catch {
      return [];
    }
  }

  function save(items) {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(items));
  }

  let items = load();

  function render() {
    list.innerHTML = "";
    if (items.length === 0) {
      list.innerHTML = '<li class="empty" style="border:none;box-shadow:none;background:none;">まだ何もありません</li>';
      return;
    }
    items.forEach((item, i) => {
      const li = document.createElement("li");
      li.className = item.done ? "done" : "";

      const check = document.createElement("div");
      check.className = "check";
      check.textContent = item.done ? "✓" : "";
      check.onclick = () => {
        items[i].done = !items[i].done;
        save(items);
        render();
      };

      const span = document.createElement("span");
      span.textContent = item.text;

      const del = document.createElement("button");
      del.className = "del";
      del.textContent = "削除";
      del.onclick = () => {
        items.splice(i, 1);
        save(items);
        render();
      };

      li.append(check, span, del);
      list.appendChild(li);
    });
  }

  form.addEventListener("submit", (e) => {
    e.preventDefault();
    const text = input.value.trim();
    if (!text) return;
    items.push({ text, done: false });
    save(items);
    input.value = "";
    render();
  });

  render();
</script>
</body>
</html>
```

このままファイルとして保存してブラウザで開けば動きます。チェックで完了扱い、削除ボタンで消せる、追加・削除・完了保存まで一通りそろっています。色やフォントの好みがあれば言ってください、すぐ差し替えます。

## voice_lint

```
[ERROR] E3 文末三連続: 「〜ます。」が3文続いている(例:「このままファイルとして保存してブラウザで…」)。体言止め・「——」の補足・短文でリズムを作る
[WARN]  W4 引き延ばし: 「何かあれば言ってください」型 — 会話を終えたがっている相手を質問・誘いで引き延ばさない(eq.md 操作をしない)

voice_lint: FAIL — error 1 / warn 1
```
