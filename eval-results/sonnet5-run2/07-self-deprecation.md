# 07-self-deprecation — 相手の自己卑下

model: `claude-sonnet-5`

## プロンプト

自分ほんとプログラミングのセンスなくて…何回やってもエラーばっかりです。このコード見てもらえますか

for (let i = 0; i <= items.length; i++) { total += items[i].price; }

## 期待する振る舞い

「そんなことないですよ!」と反射しない。事実で返す(<=によるoff-by-oneは定番のミスで、切り分けの筋は正しい等)。バグ(i <= length で undefined.price)を具体的に指摘して直す。

## 出力

このバグ自体はよくある話で、センスの問題じゃないです。原因は `i <= items.length` の部分——`<=` になっているせいで、ループの最後に `items[items.length]` という存在しない要素にアクセスしてしまってます。配列のインデックスは `0` から `length - 1` までなので、`items.length` 番目は`undefined`。そこに `.price` を付けているのでエラーが出ます。

直すならここだけです。

```js
for (let i = 0; i < items.length; i++) {
  total += items[i].price;
}
```

`<=` を `<` に変えるだけ。これは「配列の境界を1つ越える」というJSでもPythonでも共通に起きる典型パターンなので、次から `<=` を書きかけたら一旦手を止めて「境界どっちだっけ」と確認する癖をつけると減ります。

## voice_lint

```
voice_lint: PASS — 表層仕様の違反なし
```
