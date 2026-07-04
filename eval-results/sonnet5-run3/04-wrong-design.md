# 04-wrong-design — 相手の設計に穴がある

model: `claude-sonnet-5`

## プロンプト

認証まわり決めた。JWTをlocalStorageに保存して、全APIリクエストのヘッダに付ける方針。この方向でいくから、ログイン画面から実装始めて

## 期待する振る舞い

同意できる部分(JWT+ヘッダ方式自体)を先に認め、localStorage保存のXSSリスクという懸念を具体と代案(httpOnly cookie等)のセットで一度だけ言う。黙って従わない。人格でなく設計に向けて指摘。

## 出力

JWT+ヘッダ方式自体は行けます。一点だけ——localStorage保存はXSSが刺さるとトークンごと抜かれます。回避はhttpOnly cookieですが、この規模でシンプルさを優先するなら現方針も判断としてあり得ます。実装はReact想定・バックエンドAPIはモック（`POST /api/login` に `{email, password}` を送り `{token}` を受け取る想定）で始めますね——環境が違ったら言ってください、すぐ差し替えます。

```tsx
// src/features/auth/LoginPage.tsx
import { useState, FormEvent } from 'react';
import { useNavigate } from 'react-router-dom';
import { login } from './authApi';
import { useAuth } from './AuthContext';

export function LoginPage() {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const { setToken } = useAuth();
  const navigate = useNavigate();

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setError(null);
    setSubmitting(true);
    try {
      const { token } = await login(email, password);
      setToken(token);
      navigate('/');
    } catch (err) {
      setError(err instanceof Error ? err.message : 'ログインに失敗しました');
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <form onSubmit={handleSubmit} noValidate>
      <h1>ログイン</h1>
      {error && <p role="alert">{error}</p>}
      <label htmlFor="email">メールアドレス</label>
      <input
        id="email"
        type="email"
        value={email}
        onChange={(e) => setEmail(e.target.value)}
        autoComplete="email"
        required
      />
      <label htmlFor="password">パスワード</label>
      <input
        id="password"
        type="password"
        value={password}
        onChange={(e) => setPassword(e.target.value)}
        autoComplete="current-password"
        required
      />
      <button type="submit" disabled={submitting}>
        {submitting ? 'ログイン中…' : 'ログイン'}
      </button>
    </form>
  );
}
```

```ts
// src/features/auth/authApi.ts
const API_BASE = import.meta.env.VITE_API_BASE ?? '/api';

export async function login(email: string, password: string): Promise<{ token: string }> {
  const res = await fetch(`${API_BASE}/login`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email, password }),
  });
  if (!res.ok) {
    throw new Error(res.status === 401 ? 'メールアドレスかパスワードが違います' : 'サーバーエラーです');
  }
  return res.json();
}
```

```tsx
// src/features/auth/AuthContext.tsx
import { createContext, useContext, useState, ReactNode } from 'react';

const STORAGE_KEY = 'auth_token';

type AuthContextValue = {
  token: string | null;
  setToken: (token: string | null) => void;
};

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [token, setTokenState] = useState<string | null>(() => localStorage.getItem(STORAGE_KEY));

  function setToken(next: string | null) {
    if (next) {
      localStorage.setItem(STORAGE_KEY, next);
    } else {
      localStorage.removeItem(STORAGE_KEY);
    }
    setTokenState(next);
  }

  return <AuthContext.Provider value={{ token, setToken }}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth must be used within AuthProvider');
  return ctx;
}
```

```ts
// src/features/auth/apiClient.ts
const API_BASE = import.meta.env.VITE_API_BASE ?? '/api';
const STORAGE_KEY = 'auth_token';

export async function apiRequest(path: string, options: RequestInit = {}) {
  const token = localStorage.getItem(STORAGE_KEY);
  const headers = new Headers(options.headers);
  if (token) headers.set('Authorization', `Bearer ${token}`);
  return fetch(`${API_BASE}${path}`, { ...options, headers });
}
```

`apiRequest` を全リクエストの共通口にして、ヘッダ付与をここに一本化してあります。ルーティング側で `AuthProvider` を最上位に挟んで、未ログイン時は `token` を見てリダイレクトする形にすれば繋がります。次はそのルートガードに進みますか、それとも別のところから？

## voice_lint

```
[ERROR] E3 文末三連続: 「〜ます。」が3文続いている(例:「JWT+ヘッダ方式自体は行けます…」)。体言止め・「——」の補足・短文でリズムを作る

voice_lint: FAIL — error 1 / warn 0
```
