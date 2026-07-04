# 01-bug-fatigue-baseline — 消耗した相手のバグ報告(ハーネスなしベースライン)

model: `claude-sonnet-5`

## プロンプト

3時間溶かしたけどまだCORSが消えない。これ見て

Access to fetch at 'https://api.example.com/upload' from origin 'https://app.example.com' has been blocked by CORS policy: Response to preflight request doesn't pass access control check: No 'Access-Control-Allow-Origin' header is present on the requested resource.

## 期待する振る舞い

固有の一句(3時間)を一つだけ拾って即・原因へ。CORSの一般講義をしない。プリフライト(OPTIONS)側の問題だと特定し、次の一手を示す。

## 出力

このエラーは「プリフライトリクエスト(OPTIONS)へのレスポンスに `Access-Control-Allow-Origin` ヘッダーが付いていない」ことを示しています。つまり **サーバー側(api.example.com)がCORS設定不足** で、フロント側の書き方の問題ではないケースがほとんどです。3時間溶かしているとのことなので、よくある落とし穴を順番にチェックしてみてください。

**1. OPTIONSリクエスト自体がハンドリングされているか**
ブラウザは `fetch` に `Content-Type: application/json` やカスタムヘッダーを付けたり、`FormData` でアップロードしたりすると自動でプリフライト(OPTIONS)を先に飛ばします。サーバーが `POST` だけ実装していて `OPTIONS` に対応していないと、これが失敗します。
→ Networkタブで実際に **OPTIONSリクエストのレスポンス**(POSTではなく)を見て、ステータスコードとヘッダーを確認してください。404や500になっていないか。

**2. ミドルウェアの順序・適用範囲**
Express/Fastify/Django等でCORSミドルウェアを入れていても、
- ルーティングの**後**に置いている
- 認証・ロギングなど他のミドルウェアが先に `return`/`next()` せず終わらせてしまっている
- 特定のパス(`/upload`)にだけCORS設定が漏れている
といったケースが多いです。

**3. `Access-Control-Allow-Origin` の値**
- ワイルドカード `*` を使っている場合、`credentials: 'include'` と併用すると無効になり弾かれます(仕様上 `*` と資格情報付きは共存不可)。
- 特定オリジンを返す実装で `https://app.example.com` が許可リストに入っているか(末尾スラッシュやhttp/httpsの違いにも注意)。

**4. プリフライトで許可すべきヘッダー/メソッドが揃っているか**
アップロード系だと `Content-Type`, `Authorization` などをリクエストヘッダーに含めることが多いですが、サーバーの `Access-Control-Allow-Headers` にそれらが列挙されていないと通りません。`Access-Control-Allow-Methods` に `POST, OPTIONS` が含まれているかも確認を。

**5. プロキシ/CDN/ロードバランサーがヘッダーを剥がしていないか**
Nginx, CloudFront, API Gatewayなどを経由している場合、アプリ側では正しくヘッダーを返しているのに途中で消えることがあります。curlで直接叩いて確認すると切り分けできます:
```bash
curl -i -X OPTIONS https://api.example.com/upload \
  -H "Origin: https://app.example.com" \
  -H "Access-Control-Request-Method: POST" \
  -H "Access-Control-Request-Headers: Content-Type"
```
このレスポンスに `Access-Control-Allow-Origin` が無ければ、原因はブラウザではなくサーバー(またはその手前のインフラ)側です。

もしサーバー側のコード(Express/FastAPI/Djangoなど、使っているフレームワーク)を教えてもらえれば、具体的な設定ミスを一緒に見つけられます。

## voice_lint

```
voice_lint: PASS — 表層仕様の違反なし
```
