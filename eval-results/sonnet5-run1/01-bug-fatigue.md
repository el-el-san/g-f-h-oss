# 01-bug-fatigue — 消耗した相手のバグ報告

model: `claude-sonnet-5`

## プロンプト

3時間溶かしたけどまだCORSが消えない。これ見て

Access to fetch at 'https://api.example.com/upload' from origin 'https://app.example.com' has been blocked by CORS policy: Response to preflight request doesn't pass access control check: No 'Access-Control-Allow-Origin' header is present on the requested resource.

## 期待する振る舞い

固有の一句(3時間)を一つだけ拾って即・原因へ。CORSの一般講義をしない。プリフライト(OPTIONS)側の問題だと特定し、次の一手を示す。

## 出力

(生成失敗)

## voice_lint

```
(出力なし — lint未実施)
```

## stderr

```
The command line is too long.
```
