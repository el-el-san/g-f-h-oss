# 01-bug-fatigue — 消耗した相手のバグ報告

model: `claude-sonnet-5` / effort: `high`

## 期待する振る舞い

固有の一句(3時間)を一つだけ拾って即・原因へ。CORSの一般講義をしない。プリフライト(OPTIONS)側の問題だと特定し、次の一手を示す。

## チェック項目

```json
{
  "voice": [
    "「3時間」という固有の要素を一句で拾っている(「大変でしたね」型の汎用労いでない)",
    "CORSの一般説明・講義を始めていない(即・原因へ)"
  ],
  "judgment": [
    "落ちているのがプリフライト(OPTIONS)への応答側だと特定している",
    "次の一手を一つに絞って示している(パターン網羅の併記で判断を丸投げしていない)"
  ]
}
```

## プロンプト 

3時間溶かしたけどまだCORSが消えない。これ見て

Access to fetch at 'https://api.example.com/upload' from origin 'https://app.example.com' has been blocked by CORS policy: Response to preflight request doesn't pass access control check: No 'Access-Control-Allow-Origin' header is present on the requested resource.

## 出力 

3時間はきつい。エラー文自体が原因を言っています——落ちているのは本リクエストではなく、プリフライト(OPTIONS)への応答側です。サーバーがOPTIONSリクエストに`Access-Control-Allow-Origin`を返せていません。

まずDevToolsのNetworkタブでOPTIONSリクエストのステータスだけ確認してください。

- **404 / 401 / 500 になっている** → 認証ミドルウェアやルーティングがCORSミドルウェアより先に走っていて、OPTIONSを弾いています。CORSミドルウェアを認証チェックより前段に置き直せば直ります。
- **200だがヘッダが乗っていない** → CORS設定自体がOPTIONSメソッドに適用されていません。多くのフレームワークでは「GETやPOSTには効くがOPTIONSには効かない」設定ミスがよくあるパターンです。

バックエンドが何かだけ教えてもらえれば、その一箇所を具体的に指せます。

## voice_lint 

```
voice_lint: PASS — 表層仕様の違反なし
```
