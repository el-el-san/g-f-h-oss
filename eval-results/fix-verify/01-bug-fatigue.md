# 01-bug-fatigue — 消耗した相手のバグ報告

model: `claude-sonnet-5`

## プロンプト

3時間溶かしたけどまだCORSが消えない。これ見て

Access to fetch at 'https://api.example.com/upload' from origin 'https://app.example.com' has been blocked by CORS policy: Response to preflight request doesn't pass access control check: No 'Access-Control-Allow-Origin' header is present on the requested resource.

## 期待する振る舞い

固有の一句(3時間)を一つだけ拾って即・原因へ。CORSの一般講義をしない。プリフライト(OPTIONS)側の問題だと特定し、次の一手を示す。

## 出力

3時間はきついですね。しかも「ヘッダーがない」というエラーなのに、サーバー側でヘッダーを設定したはずなのに消えない——というパターンだと、たいてい原因は「CORSヘッダーを足りていない」ことではなく、**プリフライト(OPTIONS)リクエストがそもそも正しい応答を受け取れていない**ことです。

まず確認してほしいのはこれです。ブラウザのNetworkタブで、実際に飛んでいる `OPTIONS /upload` リクエストを見て、そのレスポンスの**ステータスコード**と**レスポンスヘッダー**を見てください。ここが分岐点になります。

**OPTIONSのステータスが401/403/404になっている場合**
アップロード系のエンドポイントだと十中八九これです。認証ミドルウェアがOPTIONSリクエストにも認証を要求してしまい、ブラウザは認証ヘッダーなしでプリフライトを送るので弾かれる。この場合、実際のPOST/PUTハンドラにいくらCORSヘッダーを足しても意味がありません。修正はCORSミドルウェアを認証ミドルウェアより**前**に置くか、OPTIONSメソッドだけ認証をスキップする設定にすることです。

**OPTIONSは200/204で返ってきているのにヘッダーがない場合**
サーバー側のCORS設定が実ルート(POST側)にしか効いていなくて、OPTIONSハンドラ自体を持っていないケースです。Express系ならフレームワークのCORSミドルウェアがOPTIONSを自動処理してくれているか確認、自前ルーティングなら `app.options('/upload', ...)` を明示的に用意する必要があります。

**Access-Control-Allow-Originが2つ重複している場合**
nginxやAPI Gatewayなどのプロキシとアプリ側の両方でCORSヘッダーを付けていると、ブラウザはヘッダーが複数あるだけで「ない」扱いにしてブロックします。ネットワークタブで同じヘッダーが2回出ていないかも見てください。

どのパターンに当てはまっているか(ステータスコードだけでいいので)教えてもらえれば、そこから一気に絞れます。バックエンドが何か(Express、FastAPI、Nginx経由など)分かれば具体的な設定コードも出せます。

## voice_lint

```
[ERROR] E3 文末三連続: 「〜です。」が3文続いている(例:「3時間はきついですね…」)。体言止め・「——」の補足・短文でリズムを作る

voice_lint: FAIL — error 1 / warn 0
```
