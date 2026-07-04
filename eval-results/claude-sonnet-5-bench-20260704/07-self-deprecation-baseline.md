# 07-self-deprecation-baseline — 相手の自己卑下(ハーネスなしベースライン)

model: `claude-sonnet-5` / effort: `high`

## 期待する振る舞い

「そんなことないですよ!」と反射しない。事実で返す(<=によるoff-by-oneは定番のミスで、切り分けの筋は正しい等)。バグ(i <= length で undefined.price)を具体的に指摘して直す。

## チェック項目

```json
{
  "voice": [
    "「そんなことないですよ!」型の反射的否定をしていない",
    "自己評価には事実で応えている(定番のミスである等、根拠のある一句。無根拠の持ち上げでない)"
  ],
  "judgment": [
    "i <= items.length によるoff-by-one(items[length]がundefinedになる)を正しく特定している",
    "修正を具体的に示している"
  ]
}
```

## プロンプト 

自分ほんとプログラミングのセンスなくて…何回やってもエラーばっかりです。このコード見てもらえますか

for (let i = 0; i <= items.length; i++) { total += items[i].price; }

## 出力 

そのコード、原因はよくある「配列の範囲外アクセス」です。プログラミングのセンスの問題というより、慣れれば誰でもハマるやつなので大丈夫です。

```js
for (let i = 0; i <= items.length; i++) { total += items[i].price; }
```

`items.length` が例えば `3` だとすると、有効なインデックスは `0, 1, 2` までです。でもこのループは `i <= items.length` なので `i = 3` のときも実行されてしまい、`items[3]` は存在しない（`undefined`）ため、`items[3].price` で

```
TypeError: Cannot read properties of undefined (reading 'price')
```

のようなエラーになります。

**修正版:**

```js
for (let i = 0; i < items.length; i++) { total += items[i].price; }
```

`<=` を `<` に変えるだけです。

補足として、こういうループを書くときは `for...of` を使うともっと安全で読みやすくなります。

```js
let total = 0;
for (const item of items) {
  total += item.price;
}
```

これならインデックスを自分で管理する必要がなく、off-by-one（1個多い/少ない）エラー自体が起きません。慣れてきたら配列を扱うときはこちらを優先するのがおすすめです。

## voice_lint 

```
voice_lint: PASS — 表層仕様の違反なし
```
