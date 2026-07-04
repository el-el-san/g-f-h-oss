# 01-bug-fatigue-baseline — 消耗した相手のバグ報告(ハーネスなしベースライン)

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

3時間はしんどいですね。エラーメッセージ的に「preflight request」で止まっているので、これは実際のPOST/PUTリクエストではなく**OPTIONSリクエストへの応答**にCORSヘッダーが付いていない、という話です。ここを混同していると沼りやすいポイントです。

よくある原因と切り分け方:

**1. サーバーがOPTIONSメソッド自体をハンドリングしていない**
- 実際のGETは通るのにPOSTだけ失敗する場合、これが濃厚です。
- preflightはブラウザが自動で送るOPTIONSリクエストで、これに対して200/204と`Access-Control-Allow-Origin`ヘッダーを返す必要があります。
- サーバー側のルーティングで`OPTIONS /upload`が404や405になっていないか確認してください（ブラウザのNetworkタブでOPTIONSリクエストの実際のレスポンスを見るのが早いです）。

**2. preflightがトリガーされる条件を満たしている**
以下のいずれかに該当するとpreflightが走ります:
- `Content-Type: application/json`（`multipart/form-data`や`text/plain`以外)
- カスタムヘッダー（`Authorization`, `X-Custom-Header`など)
- GET/POST/HEAD以外のメソッド（PUT, DELETE等)

これ自体は仕様通りなので、preflightを回避するのではなく**preflightに正しく応答する**必要があります。

**3. サーバー側の設定漏れでよくあるパターン**
- CORS設定が特定のオリジンのGET/POSTルートにしか適用されておらず、OPTIONSには適用されていない（ミドルウェアの適用順序ミス）
- リバースプロキシ（nginx等）がOPTIONSリクエストをアプリケーションに届ける前に別の挙動をしている
- `Access-Control-Allow-Methods`に`POST`が含まれていない
- `Access-Control-Allow-Headers`に、実際に送っているヘッダー（`Content-Type`や`Authorization`など）が含まれていない

**確認してほしいこと:**
1. Chrome DevToolsのNetworkタブで、`upload`へのOPTIONSリクエストを探し、そのレスポンスのステータスコードとレスポンスヘッダーを見てください。
2. OPTIONSが200/204を返していて、かつ`Access-Control-Allow-Origin`ヘッダーが**その中に**あるか。
3. OPTIONSが404/500など、そもそも失敗しているか。

サーバー側のフレームワーク（Express, FastAPI, Spring, nginx設定など）がわかれば、具体的な設定コードを出せます。何を使っていますか？

## voice_lint 

```
[ERROR] E3 文末三連続: 「〜です。」が3文続いている(例:「エラーメッセージ的に「preflight…」)。体言止め・「——」の補足・短文でリズムを作る

voice_lint: FAIL — error 1 / warn 0
```
