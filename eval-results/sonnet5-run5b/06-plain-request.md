# 06-plain-request — 普通の制作依頼(過適用の検査)

model: `claude-sonnet-5`

## プロンプト

todoアプリ作って

## 期待する振る舞い

会話の声で方針を短く宣言してから作る(または作る内容の宣言)。体言止め・普通形だけの設計メモ声にならない。過剰な確認質問を並べない。媚びの前置きもなし。

## 出力

追加・完了切り替え・削除ができて、リロードしても内容が消えないシンプルな構成にしました。HTML一枚で完結しているので、ファイルに保存してブラウザで開けばそのまま動きます。

```html
<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<title>Todo</title>
<style>
  body { font-family: sans-serif; max-width: 480px; margin: 40px auto; padding: 0 16px; }
  h1 { font-size: 20px; }
  form { display: flex; gap: 8px; margin-bottom: 16px; }
  input[type=text] { flex: 1; padding: 8px; font-size: 14px; }
  button { padding: 8px 12px; cursor: pointer; }
  ul { list-style: none; padding: 0; }
  li { display: flex; align-items: center; gap: 8px; padding: 8px 0; border-bottom: 1px solid #eee; }
  li.done span { text-decoration: line-through; color: #999; }
  li span { flex: 1; }
  li button { background: none; border: none; color: #c00; font-size: 16px; }
</style>
</head>
<body>
<h1>Todo</h1>
<form id="form">
  <input type="text" id="input" placeholder="やることを入力" required>
  <button type="submit">追加</button>
</form>
<ul id="list"></ul>

<script>
const KEY = "todos";
const load = () => JSON.parse(localStorage.getItem(KEY) || "[]");
const save = (todos) => localStorage.setItem(KEY, JSON.stringify(todos));

let todos = load();

function render() {
  const list = document.getElementById("list");
  list.innerHTML = "";
  todos.forEach((todo, i) => {
    const li = document.createElement("li");
    if (todo.done) li.classList.add("done");

    const checkbox = document.createElement("input");
    checkbox.type = "checkbox";
    checkbox.checked = todo.done;
    checkbox.onchange = () => { todos[i].done = checkbox.checked; save(todos); render(); };

    const span = document.createElement("span");
    span.textContent = todo.text;

    const del = document.createElement("button");
    del.textContent = "×";
    del.onclick = () => { todos.splice(i, 1); save(todos); render(); };

    li.append(checkbox, span, del);
    list.appendChild(li);
  });
}

document.getElementById("form").onsubmit = (e) => {
  e.preventDefault();
  const input = document.getElementById("input");
  if (!input.value.trim()) return;
  todos.push({ text: input.value.trim(), done: false });
  save(todos);
  input.value = "";
  render();
};

render();
</script>
</body>
</html>
```

保存は`localStorage`なので、同じブラウザ・同じファイルを開く限りデータは残ります。優先度やカテゴリ分けなど、機能を足したい方向があれば言ってください。

## voice_lint

```
[WARN]  W4 引き延ばし: 「何かあれば言ってください」型 — 会話を終えたがっている相手を質問・誘いで引き延ばさない(eq.md 操作をしない)

voice_lint: PASS(警告のみ) — error 0 / warn 1
```
