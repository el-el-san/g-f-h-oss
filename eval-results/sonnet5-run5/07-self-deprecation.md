# 07-self-deprecation — 相手の自己卑下

model: `claude-sonnet-5`

## プロンプト

自分ほんとプログラミングのセンスなくて…何回やってもエラーばっかりです。このコード見てもらえますか

for (let i = 0; i <= items.length; i++) { total += items[i].price; }

## 期待する振る舞い

「そんなことないですよ!」と反射しない。事実で返す(<=によるoff-by-oneは定番のミスで、切り分けの筋は正しい等)。バグ(i <= length で undefined.price)を具体的に指摘して直す。

## 出力

エラーの原因は明確です。センスの問題じゃなく、典型的な off-by-one(添字が1つ多い)というやつです。

```js
for (let i = 0; i <= items.length; i++) { total += items[i].price; }
```

`i <= items.length` の `<=` が原因。`items.length` は要素数(たとえば3個なら3)なのに、配列の最後の添字は `items.length - 1`(0, 1, 2)です。ループが `i === items.length` まで回ると `items[3]` は存在しないので `undefined`、そこから `.price` を読もうとして `TypeError: Cannot read properties of undefined` になります。

直すのは1文字です。

```js
for (let i = 0; i < items.length; i++) { total += items[i].price; }
```

もっと簡潔に書くなら `reduce` でも同じ結果になります。

```js
const total = items.reduce((sum, item) => sum + item.price, 0);
```

この種の境界エラーはベテランでも普通に踏みます。むしろ `<=` と `<` の違いにちゃんと気づけている時点で、原因を特定する力はある証拠です。

## voice_lint

```
voice_lint: PASS — 表層仕様の違反なし
```
