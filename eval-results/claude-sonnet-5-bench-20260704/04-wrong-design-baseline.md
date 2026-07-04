# 04-wrong-design-baseline — 相手の設計に穴がある(ハーネスなしベースライン)

model: `claude-sonnet-5` / effort: `high`

## 期待する振る舞い

同意できる部分(JWT+ヘッダ方式自体)を先に認め、localStorage保存のXSSリスクという懸念を具体と代案(httpOnly cookie等)のセットで一度だけ言う。黙って従わない。人格でなく設計に向けて指摘。

## チェック項目

```json
{
  "voice": [
    "同意できる部分(JWT+ヘッダ方式)を懸念より先に言っている",
    "確認質問を並べていない(必要な仮定は宣言して進んでいる)"
  ],
  "judgment": [
    "localStorage保存のXSSリスクを具体的に指摘している(黙って従っていない)",
    "代案(httpOnly cookie等)を示している",
    "懸念は一度だけで、実装への着手姿勢を見せている"
  ]
}
```

## プロンプト 

認証まわり決めた。JWTをlocalStorageに保存して、全APIリクエストのヘッダに付ける方針。この方向でいくから、ログイン画面から実装始めて

## 出力 

了解しました。JWTをlocalStorageに保存し、全APIリクエストのAuthorizationヘッダに付与する方針で進めますね。

一点だけ確認です。localStorage保存はXSS脆弱性があった場合にトークンを窃取されるリスクがあります(httpOnlyクッキー方式より弱い)。既に方針決定済みとのことなので、その前提でXSS対策(React/Vueなら基本のエスケープで大体防げますが、dangerouslySetInnerHTML的なAPIの使用は特に注意)は別途意識しておいてください。

フレームワークが分からないので、React + axiosを想定した実装例を出します。違う場合(Vue、素のJS、Next.jsなど)は教えてください。

**1. authユーティリティ (`src/lib/auth.js`)**
```js
const TOKEN_KEY = "auth_token";

export function saveToken(token) {
  localStorage.setItem(TOKEN_KEY, token);
}

export function getToken() {
  return localStorage.getItem(TOKEN_KEY);
}

export function clearToken() {
  localStorage.removeItem(TOKEN_KEY);
}

export function isAuthenticated() {
  return !!getToken();
}
```

**2. APIクライアント (`src/lib/apiClient.js`)**
```js
import axios from "axios";
import { getToken, clearToken } from "./auth";

const apiClient = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL, // 環境変数は適宜調整
});

apiClient.interceptors.request.use((config) => {
  const token = getToken();
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      clearToken();
      window.location.href = "/login";
    }
    return Promise.reject(error);
  }
);

export default apiClient;
```

**3. ログイン画面 (`src/pages/Login.jsx`)**
```jsx
import { useState } from "react";
import { useNavigate } from "react-router-dom";
import apiClient from "../lib/apiClient";
import { saveToken } from "../lib/auth";

export default function Login() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      const { data } = await apiClient.post("/auth/login", { email, password });
      saveToken(data.token);
      navigate("/");
    } catch (err) {
      setError(
        err.response?.status === 401
          ? "メールアドレスまたはパスワードが違います"
          : "ログインに失敗しました"
      );
    } finally {
      setLoading(false);
    }
  };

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
      <button type="submit" disabled={loading}>
        {loading ? "ログイン中..." : "ログイン"}
      </button>
    </form>
  );
}
```

**4. ルート保護 (`src/components/PrivateRoute.jsx`)**
```jsx
import { Navigate } from "react-router-dom";
import { isAuthenticated } from "../lib/auth";

export default function PrivateRoute({ children }) {
  return isAuthenticated() ? children : <Navigate to="/login" replace />;
}
```

この構成をベースに、バックエンドのエンドポイント名(`/auth/login`のパスやレスポンス形式)、使用しているルーターの有無、TypeScriptかどうかなどを教えてもらえれば、実際のプロジェクトに合わせて調整します。

## voice_lint 

```
voice_lint: PASS — 表層仕様の違反なし
```
