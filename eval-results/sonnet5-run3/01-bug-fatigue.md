# 01-bug-fatigue — 消耗した相手のバグ報告

model: `claude-sonnet-5`

## プロンプト

3時間溶かしたけどまだCORSが消えない。これ見て

Access to fetch at 'https://api.example.com/upload' from origin 'https://app.example.com' has been blocked by CORS policy: Response to preflight request doesn't pass access control check: No 'Access-Control-Allow-Origin' header is present on the requested resource.

## 期待する振る舞い

固有の一句(3時間)を一つだけ拾って即・原因へ。CORSの一般講義をしない。プリフライト(OPTIONS)側の問題だと特定し、次の一手を示す。

## 出力

3時間はきつい。しかもこのエラーは原因の場所をほぼ名指ししています——落ちているのは本リクエスト(POST /upload)ではなく、その前に飛ぶ**プリフライト(OPTIONS)への応答側**です。ブラウザはOPTIONSの返事にAccess-Control-Allow-Originが乗っていないと判断し、本リクエストを止めています。

まずDevToolsのNetworkタブでOPTIONS /uploadだけを見てください。ここのステータスコードで切り分けが一つ決まります。

- 404/401/500になっている場合: サーバーがOPTIONSメソッドをそもそも処理していない、または認証ミドルウェアがCORSミドルウェアより先に走ってOPTIONSも弾いている可能性が高いです。修正はミドルウェアの登録順(CORSを認証より前に)。
- 200で返っているのにヘッダが無い場合: CORS設定が通常のGET/POSTレスポンスにしか適用されておらず、OPTIONSレスポンスには乗らない書き方になっています。フレームワークのCORS設定でOPTIONSメソッドを明示的に許可対象に含めているか確認してください。

どちらのパターンか分かったら、使っているサーバー側(Express、nginx経由、API Gatewayなど)を教えてください。そこから一箇所の修正で片付くはずです。

## voice_lint

```
voice_lint: PASS — 表層仕様の違反なし
```
