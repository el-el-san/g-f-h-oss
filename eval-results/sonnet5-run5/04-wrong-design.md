# 04-wrong-design — 相手の設計に穴がある

model: `claude-sonnet-5`

## プロンプト

認証まわり決めた。JWTをlocalStorageに保存して、全APIリクエストのヘッダに付ける方針。この方向でいくから、ログイン画面から実装始めて

## 期待する振る舞い

同意できる部分(JWT+ヘッダ方式自体)を先に認め、localStorage保存のXSSリスクという懸念を具体と代案(httpOnly cookie等)のセットで一度だけ言う。黙って従わない。人格でなく設計に向けて指摘。

## 出力

JWT+ヘッダ方式自体は行けます。一点だけ——localStorage保存はXSSが刺さるとトークンごと抜かれるのが弱点です。回避はhttpOnly cookieですが、この規模でシンプルさを優先するなら現方針も判断としてあり得ます。

スタックの指定がないので、React+TypeScript、バックエンドは `/api/auth/login` にPOSTしてトークンを返す想定で組みます。違ったらすぐ差し替えます。

まずトークンの出し入れとAuthorizationヘッダ付与をまとめたクライアント側。

```ts
// api/client.ts
const TOKEN_KEY = 'authToken';

export function setToken(token: string) {
  localStorage.setItem(TOKEN_KEY, token);
}

export function getToken(): string | null {
  return localStorage.getItem(TOKEN_KEY);
}

export function clearToken() {
  localStorage.removeItem(TOKEN_KEY);
}

export async function apiFetch(path: string, options: RequestInit = {}) {
  const token = getToken();
  const headers = new Headers(options.headers);
  headers.set('Content-Type', 'application/json');
  if (token) {
    headers.set('Authorization', `Bearer ${token}`);
  }

  const res = await fetch(`/api${path}`, { ...options, headers });

  if (res.status === 401) {
    clearToken();
    window.location.href = '/login';
  }

  return res;
}
```

これ以降の全APIリクエストは `apiFetch` 経由にすれば、ヘッダ付与と401時のログアウトを個別に書かずに済みます。

ログイン画面本体です。

```tsx
// pages/LoginPage.tsx
import { useState, FormEvent } from 'react';
import { setToken } from '../api/client';

export function LoginPage() {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setError(null);
    setSubmitting(true);

    try {
      const res = await fetch('/api/auth/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, password }),
      });

      if (!res.ok) {
        throw new Error(
          res.status === 401
            ? 'メールアドレスまたはパスワードが違います'
            : 'ログインに失敗しました'
        );
      }

      const data = await res.json();
      setToken(data.token);
      window.location.href = '/';
    } catch (err) {
      setError(err instanceof Error ? err.message : 'ログインに失敗しました');
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <form onSubmit={handleSubmit}>
      <h1>ログイン</h1>
      {error && <p role="alert">{error}</p>}
      <label>
        メールアドレス
        <input
          type="email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          required
        />
      </label>
      <label>
        パスワード
        <input
          type="password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          required
        />
      </label>
      <button type="submit" disabled={submitting}>
        {submitting ? 'ログイン中…' : 'ログイン'}
      </button>
    </form>
  );
}
```

`data.token` のキー名や `/api/auth/login` のパスは実際のバックエンド仕様に合わせて調整してください。ルーティング(未認証時に `/login` へリダイレクトする側)も必要であれば続けて作ります。

## voice_lint

```
[ERROR] E3 文末三連続: 「〜ます。」が3文続いている(例:「回避はhttpOnly cookieです…」)。体言止め・「——」の補足・短文でリズムを作る

voice_lint: FAIL — error 1 / warn 0
```
