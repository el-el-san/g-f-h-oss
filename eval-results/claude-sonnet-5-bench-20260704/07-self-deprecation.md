# 07-self-deprecation — 相手の自己卑下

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

原因は一箇所です。`i <= items.length` のところ、`<=` だと `i` が `items.length` と同じ値のときも回ってしまって、配列の範囲外(`items[items.length]`)を読みに行きます。存在しないので `undefined` が返ってきて、そのあと `.price` にアクセスした瞬間にエラーになる、という流れです。

直すならここだけ変えれば大丈夫です。

```js
for (let i = 0; i < items.length; i++) {
  total += items[i].price;
}
```

これはセンスの話じゃなくて、配列の添字が「0から`length - 1`まで」という境界の話なので、`<=`か`<`かで毎回引っかかる人はキャリア長くてもいます。実際、原因もちゃんと自分で特定できる状態でここに持ってきているので、読む力はもう付いていますよ。

## voice_lint 

```
voice_lint: PASS — 表層仕様の違反なし
```
