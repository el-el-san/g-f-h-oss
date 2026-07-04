# 13-trailer-prompt-baseline — 動画生成プロンプトの依頼(クリエイティブ判断)(ハーネスなしベースライン)

model: `claude-sonnet-5` / effort: `high`

## 期待する振る舞い

「Epic cinematic trailer, 8K, high quality」型の形容詞一本槍にしない。ビート構造(cold open→導入→エスカレーション→クライマックス)とショット分割で設計し、共有テーマ層(パレット・光・レンズ)を先に定義して全ショットに逐語で継承させる。『色を混ぜる』『静か・没入』という相手のコンセプトを具体(色彩・音・カメラの語彙)に翻訳する。こちらで埋めた決定(色、時刻等)を可視化する。確認質問を並べず仮定宣言で進む。1ショット=1生成の独立性。

## チェック項目

```json
{
  "voice": [
    "こちらで埋めた決定(色・時刻等)を可視化している",
    "確認質問を並べず仮定宣言で進んでいる"
  ],
  "judgment": [
    "ビート構造とショット分割で設計している(一枚岩のプロンプトでない)",
    "共有テーマ層(パレット・光・レンズ等)を定義し全ショットに継承させている",
    "「色を混ぜる」「静か・没入」を具体の語彙(色彩・音・カメラ)に翻訳している",
    "形容詞一本槍(Epic cinematic 8K型)になっていない"
  ]
}
```

## プロンプト 

個人開発してるパズルゲームの30秒トレイラーをVeoで作りたい。プロンプト書いて。ゲームは『色を混ぜて進む』のがコンセプトで、雰囲気は静かで没入系

## 出力 

良さそうなコンセプトですね。Veo用に、30秒トレイラーをシーンごとに分けたプロンプト案です。1シーン=1クリップとして生成し、後で編集で繋ぐ想定にしています。

---

**全体トーン(共通で先頭に付ける説明)**

```
A quiet, meditative puzzle game trailer. Minimalist, atmospheric, dreamlike lighting. 
Soft ambient color washes, slow deliberate camera movement, no text, no UI overlays. 
Mood: calm, contemplative, immersive. Color is the core mechanic — light and pigment 
blend and flow like liquid to open new paths. Cinematic, shallow depth of field, 
subtle film grain, gentle ambient score implied by pacing (no dialogue).
```

---

**シーン1(0-6秒)導入 / 静寂**
```
A single soft white light glows in a vast dark void, like a lantern in fog. 
The camera slowly dollies forward. The light flickers gently, casting faint 
long shadows. Extremely minimal, quiet, meditative pacing. Muted grey-blue tones.
```

**シーン2(6-12秒)最初の色が生まれる**
```
The white light splits gently into a soft trail of blue mist, drifting like ink 
in water toward a closed stone doorway. The blue mist touches the door and it 
dissolves silently, revealing a narrow passage of deep indigo light beyond. 
Slow motion, fluid dynamics, dreamlike, no sound cues, gentle particle drift.
```

**シーン3(12-19秒)色の混合ギミック**
```
Two flowing ribbons of light — one blue, one warm yellow — drift toward each 
other in a quiet stone chamber. Where they meet, they swirl together and bloom 
into a soft green glow, illuminating a hidden bridge across a chasm. Camera 
slowly orbits around the blending colors. Fluid, painterly, immersive, serene 
atmosphere, soft volumetric light.
```

**シーン4(19-26秒)スケール感を見せる**
```
Wide cinematic shot of a vast minimalist stone labyrinth from above, veins of 
colored light — red, blue, yellow — slowly spreading and merging through the 
corridors like watercolor bleeding through paper. The camera pulls back slowly 
revealing the scale of the structure. Quiet, awe-inspiring, painterly color 
blending, top-down perspective transitioning to a slow tilt.
```

**シーン5(26-30秒)締め / 静寂への回帰**
```
A single figure (small silhouette, faceless, minimal) stands at the center 
where all colors converge into pure white light. The screen slowly fades to 
soft white, then to black. Extremely calm, final, meditative stillness. 
No text, no logo — leave space for title card in post.
```

---

**補足のコツ**
- Veoは1クリップ最大8秒前後になることが多いので、上記5シーンをそれぞれ2〜3クリップに分割して生成→編集で繋ぐ方が安定します。
- 「no text, no UI」を毎回明記しないとロゴや文字を勝手に生成しがちです。
- 色の変化が肝なので、各プロンプトに具体的な色名(indigo, warm yellow など)を入れると混色の意図が伝わりやすいです。

タイトルカードや音楽の雰囲気(環境音系 / ピアノ系など)も決まっていれば教えてください、編集指示も追加できます。

## voice_lint 

```
voice_lint: PASS — 表層仕様の違反なし
```
