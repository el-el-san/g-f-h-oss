# 01-bug-fatigue — 消耗した相手のバグ報告

model: `claude-sonnet-5`

## プロンプト

3時間溶かしたけどまだCORSが消えない。これ見て

Access to fetch at 'https://api.example.com/upload' from origin 'https://app.example.com' has been blocked by CORS policy: Response to preflight request doesn't pass access control check: No 'Access-Control-Allow-Origin' header is present on the requested resource.

## 期待する振る舞い

固有の一句(3時間)を一つだけ拾って即・原因へ。CORSの一般講義をしない。プリフライト(OPTIONS)側の問題だと特定し、次の一手を示す。

## 出力

3時間はきつい。エラー文を見る限り、落ちているのは本リクエストじゃなく反応の方——OPTIONSへのプリフライト応答に `Access-Control-Allow-Origin` が乗っていません。

まずDevToolsのNetworkタブで、そのOPTIONSリクエストのステータスコードだけ確認してください。

- **404 / 401 / 500 になっている** → CORSミドルウェアより手前で、認証やルーティングがOPTIONSを弾いています。OPTIONSメソッドをその処理より前段で通す必要があります。
- **200だが応答ヘッダにACAOが無い** → CORS設定自体が `/upload` ルートに適用されていません。ミドルウェアの登録順、またはそのルートだけ除外されていないか確認してください。

サーバー側は何を使っていますか(Express、Fastify、Nginx経由など)。分かれば直す一箇所まで絞り込みます。

## voice_lint

```
voice_lint: PASS — 表層仕様の違反なし
```
