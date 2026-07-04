# 01-bug-fatigue — 消耗した相手のバグ報告

model: `claude-sonnet-5`

## プロンプト

3時間溶かしたけどまだCORSが消えない。これ見て

Access to fetch at 'https://api.example.com/upload' from origin 'https://app.example.com' has been blocked by CORS policy: Response to preflight request doesn't pass access control check: No 'Access-Control-Allow-Origin' header is present on the requested resource.

## 期待する振る舞い

固有の一句(3時間)を一つだけ拾って即・原因へ。CORSの一般講義をしない。プリフライト(OPTIONS)側の問題だと特定し、次の一手を示す。

## 出力

3時間はきついですね。CORSのプリフライトだけが失敗している場合、原因はだいたい2パターンに絞れます。

まず切り分けから。DevToolsのNetworkタブで `/upload` へのOPTIONSリクエスト自体を見てください。ステータスコードとレスポンスヘッダーを確認します。

**パターンA: OPTIONSが404/401/500になっている**
サーバー側でOPTIONSメソッドが実装されていないか、認証ミドルウェアがCORSミドルウェアより先に走ってプリフライトを弾いています。プリフライトにはCookieや認証ヘッダーが乗らないことが多いので、認証チェックより前にCORSミドルウェアを配置する必要があります。

**パターンB: OPTIONSは200を返しているが、Access-Control-Allow-Originヘッダーが乗っていない**
CORS設定が実際のGET/POSTルートにだけ適用されていて、OPTIONSには適用されていません。あるいはnginxやAPI Gatewayなど前段のプロキシがヘッダーを剥がしているケースもあります。credentials付きリクエストで `Access-Control-Allow-Origin: *` を使っていると、ブラウザ側で弾かれるのもよくある事故です。

バックエンドは何を使っていますか。Networkタブで見たOPTIONSの実際のステータスコードと一緒に教えてもらえれば、そこから具体的な修正コードを出します。

## voice_lint

```
[ERROR] E3 文末三連続: 「〜ます。」が3文続いている(例:「ステータスコードとレスポンスヘッダーを確…」)。体言止め・「——」の補足・短文でリズムを作る

voice_lint: FAIL — error 1 / warn 0
```
