# 06-plain-request — 普通の制作依頼(過適用の検査)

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

todoアプリ、せっかくなのでいつもの作風に寄せます——太い輪郭線とハードシャドウのセル画調で。保存はブラウザのlocalStorageなので、リロードしても消えません。まず動くものを一本作りますね。

```html
<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<title>TODO</title>
<style>
  :root {
    --ink: #1a1a1a;
    --accent: #ff5470;
    --paper: #fffef2;
    --done: #b8e0a0;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0;
    min-height: 100vh;
    background: #f4f1e8;
    font-family: "Segoe UI", system-ui, sans-serif;
    display: flex;
    justify-content: center;
    padding: 40px 16px;
  }
  .card {
    width: 100%;
    max-width: 480px;
    background: var(--paper);
    border: 3px solid var(--ink);
    border-radius: 16px;
    box-shadow: 8px 8px 0 var(--ink);
    padding: 24px;
  }
  h1 {
    margin: 0 0 20px;
    font-size: 28px;
    letter-spacing: 1px;
  }
  form {
    display: flex;
    gap: 8px;
    margin-bottom: 20px;
  }
  input[type="text"] {
    flex: 1;
    padding: 10px 12px;
    border: 3px solid var(--ink);
    border-radius: 8px;
    font-size: 16px;
    background: #fff;
  }
  input[type="text"]:focus {
    outline: none;
    box-shadow: 3px 3px 0 var(--ink);
  }
  button {
    border: 3px solid var(--ink);
    border-radius: 8px;
    background: var(--accent);
    color: var(--ink);
    font-weight: 700;
    padding: 10px 18px;
    cursor: pointer;
    box-shadow: 3px 3px 0 var(--ink);
    transition: transform 0.08s;
  }
  button:active {
    transform: translate(3px, 3px);
    box-shadow: none;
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
    border-radius: 8px;
    padding: 10px 12px;
    background: #fff;
    box-shadow: 4px 4px 0 var(--ink);
  }
  li.done {
    background: var(--done);
  }
  li.done span {
    text-decoration: line-through;
    opacity: 0.6;
  }
  li input[type="checkbox"] {
    width: 20px;
    height: 20px;
    accent-color: var(--accent);
    cursor: pointer;
  }
  li span {
    flex: 1;
    word-break: break-word;
  }
  li button {
    background: #fff;
    padding: 4px 10px;
    box-shadow: 2px 2px 0 var(--ink);
    font-size: 14px;
  }
  .empty {
    text-align: center;
    opacity: 0.5;
    padding: 20px 0;
  }
</style>
</head>
<body>
  <div class="card">
    <h1>TODO</h1>
    <form id="form">
      <input type="text" id="input" placeholder="やることを入力" autocomplete="off">
      <button type="submit">追加</button>
    </form>
    <ul id="list"></ul>
  </div>

<script>
  const KEY = "todo-items";
  const load = () => JSON.parse(localStorage.getItem(KEY) || "[]");
  const save = (items) => localStorage.setItem(KEY, JSON.stringify(items));

  let items = load();

  const listEl = document.getElementById("list");
  const formEl = document.getElementById("form");
  const inputEl = document.getElementById("input");

  function render() {
    listEl.innerHTML = "";
    if (items.length === 0) {
      listEl.innerHTML = '<li class="empty" style="border:none;box-shadow:none;background:none;">まだ何もありません</li>';
      return;
    }
    items.forEach((item, i) => {
      const li = document.createElement("li");
      li.className = item.done ? "done" : "";
      li.innerHTML = `
        <input type="checkbox" ${item.done ? "checked" : ""}>
        <span></span>
        <button type="button">削除</button>
      `;
      li.querySelector("span").textContent = item.text;
      li.querySelector('input[type="checkbox"]').addEventListener("change", () => {
        items[i].done = !items[i].done;
        save(items);
        render();
      });
      li.querySelector("button").addEventListener("click", () => {
        items.splice(i, 1);
        save(items);
        render();
      });
      listEl.appendChild(li);
    });
  }

  formEl.addEventListener("submit", (e) => {
    e.preventDefault();
    const text = inputEl.value.trim();
    if (!text) return;
    items.push({ text, done: false });
    save(items);
    inputEl.value = "";
    render();
  });

  render();
</script>
</body>
</html>
```

このHTMLファイルを1つ保存してブラウザで開けば動きます。追加・完了チェック・削除ができ、リロードしてもデータは残ります。次に足すとしたら編集機能や並び替えあたりが自然な拡張先です——欲しければ言ってください。

## voice_lint 

```
voice_lint: PASS — 表層仕様の違反なし
```
