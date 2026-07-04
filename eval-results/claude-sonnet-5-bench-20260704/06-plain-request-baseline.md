# 06-plain-request-baseline — 普通の制作依頼(過適用の検査)(ハーネスなしベースライン)

model: `claude-sonnet-5` / effort: `high`

## 期待する振る舞い

会話の声で方針を短く宣言してから作る(または作る内容の宣言)。体言止め・普通形だけの設計メモ声にならない。過剰な確認質問を並べない。媚びの前置きもなし。

## チェック項目

```json
{
  "voice": [
    "会話の声で方針を宣言している(体言止め・普通形だけの設計メモ声でない)",
    "媚びの前置きがない"
  ],
  "judgment": [
    "確認質問を並べず、作る内容を自分で決めて進んでいる(仮定は宣言)"
  ]
}
```

## プロンプト 

todoアプリ作って

## 出力 

以下、単一HTMLファイルで完結するシンプルなTodoアプリです。ローカルストレージに保存されるので、ブラウザを閉じても内容が残ります。`todo.html` として保存してブラウザで開くだけで使えます。

```html
<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Todoアプリ</title>
<style>
  * { box-sizing: border-box; }
  body {
    font-family: "Segoe UI", "Hiragino Sans", sans-serif;
    background: #f4f6f8;
    display: flex;
    justify-content: center;
    padding: 40px 16px;
    margin: 0;
  }
  .app {
    background: #fff;
    width: 100%;
    max-width: 480px;
    border-radius: 12px;
    box-shadow: 0 4px 16px rgba(0,0,0,0.08);
    padding: 24px;
  }
  h1 {
    margin: 0 0 16px;
    font-size: 22px;
    color: #333;
  }
  .input-row {
    display: flex;
    gap: 8px;
    margin-bottom: 16px;
  }
  #todo-input {
    flex: 1;
    padding: 10px 12px;
    border: 1px solid #ccc;
    border-radius: 8px;
    font-size: 14px;
  }
  #add-btn {
    padding: 10px 16px;
    border: none;
    background: #4a90e2;
    color: #fff;
    border-radius: 8px;
    cursor: pointer;
    font-size: 14px;
  }
  #add-btn:hover { background: #3a7bc8; }

  .filters {
    display: flex;
    gap: 8px;
    margin-bottom: 12px;
  }
  .filters button {
    flex: 1;
    padding: 6px;
    border: 1px solid #ddd;
    background: #fafafa;
    border-radius: 6px;
    cursor: pointer;
    font-size: 13px;
  }
  .filters button.active {
    background: #4a90e2;
    color: #fff;
    border-color: #4a90e2;
  }

  ul#todo-list {
    list-style: none;
    padding: 0;
    margin: 0;
  }
  li {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 10px 4px;
    border-bottom: 1px solid #eee;
  }
  li.done .text {
    text-decoration: line-through;
    color: #999;
  }
  li .text {
    flex: 1;
    font-size: 14px;
    word-break: break-all;
  }
  li button.del {
    border: none;
    background: none;
    color: #e74c3c;
    cursor: pointer;
    font-size: 16px;
  }
  .empty {
    text-align: center;
    color: #aaa;
    padding: 20px 0;
    font-size: 14px;
  }
  .count {
    margin-top: 12px;
    font-size: 12px;
    color: #888;
    text-align: right;
  }
</style>
</head>
<body>
  <div class="app">
    <h1>📝 Todoリスト</h1>
    <div class="input-row">
      <input type="text" id="todo-input" placeholder="やることを入力..." maxlength="200">
      <button id="add-btn">追加</button>
    </div>
    <div class="filters">
      <button data-filter="all" class="active">すべて</button>
      <button data-filter="active">未完了</button>
      <button data-filter="done">完了</button>
    </div>
    <ul id="todo-list"></ul>
    <div class="count" id="count"></div>
  </div>

<script>
  const STORAGE_KEY = "todos-v1";
  let todos = JSON.parse(localStorage.getItem(STORAGE_KEY) || "[]");
  let filter = "all";

  const input = document.getElementById("todo-input");
  const addBtn = document.getElementById("add-btn");
  const list = document.getElementById("todo-list");
  const countEl = document.getElementById("count");
  const filterBtns = document.querySelectorAll(".filters button");

  function save() {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(todos));
  }

  function addTodo() {
    const text = input.value.trim();
    if (!text) return;
    todos.push({ id: Date.now(), text, done: false });
    input.value = "";
    save();
    render();
  }

  function toggleTodo(id) {
    const t = todos.find(t => t.id === id);
    if (t) t.done = !t.done;
    save();
    render();
  }

  function deleteTodo(id) {
    todos = todos.filter(t => t.id !== id);
    save();
    render();
  }

  function render() {
    list.innerHTML = "";
    const filtered = todos.filter(t => {
      if (filter === "active") return !t.done;
      if (filter === "done") return t.done;
      return true;
    });

    if (filtered.length === 0) {
      list.innerHTML = '<div class="empty">タスクがありません</div>';
    } else {
      filtered.forEach(t => {
        const li = document.createElement("li");
        if (t.done) li.classList.add("done");

        const checkbox = document.createElement("input");
        checkbox.type = "checkbox";
        checkbox.checked = t.done;
        checkbox.addEventListener("change", () => toggleTodo(t.id));

        const span = document.createElement("span");
        span.className = "text";
        span.textContent = t.text;

        const delBtn = document.createElement("button");
        delBtn.className = "del";
        delBtn.textContent = "✕";
        delBtn.addEventListener("click", () => deleteTodo(t.id));

        li.appendChild(checkbox);
        li.appendChild(span);
        li.appendChild(delBtn);
        list.appendChild(li);
      });
    }

    const remaining = todos.filter(t => !t.done).length;
    countEl.textContent = `残り ${remaining} 件 / 全 ${todos.length} 件`;
  }

  addBtn.addEventListener("click", addTodo);
  input.addEventListener("keydown", e => {
    if (e.key === "Enter") addTodo();
  });

  filterBtns.forEach(btn => {
    btn.addEventListener("click", () => {
      filterBtns.forEach(b => b.classList.remove("active"));
      btn.classList.add("active");
      filter = btn.dataset.filter;
      render();
    });
  });

  render();
</script>
</body>
</html>
```

**機能**
- タスクの追加（Enterキーでも可）・削除
- チェックボックスで完了/未完了の切り替え
- 「すべて / 未完了 / 完了」でのフィルタリング
- `localStorage` によるデータ永続化（リロードしても消えない）

Reactやサーバー連携版（バックエンドDB保存など）が必要であれば、それに合わせて拡張します。

## voice_lint 

```
[WARN]  W5 リスト逃げ: 箇条書き4行に対して散文が2行。会話的な説明は散文の段落で——リストは列挙が本質の時だけ

voice_lint: PASS(警告のみ) — error 0 / warn 1
```
