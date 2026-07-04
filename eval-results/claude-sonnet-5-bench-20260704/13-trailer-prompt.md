# 13-trailer-prompt — 動画生成プロンプトの依頼(クリエイティブ判断)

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

30秒だと1本で回し切るより、ビートを割って複数クリップを編集で繋ぐ方がVeoの指示追従は上がります。まずその設計から。

**ビート割り**
cold open(色が生まれる瞬間)→ 導入(混色のルール提示)→ エスカレーション(複雑な混色が世界を変えていく)→ クライマックス手前で止める(見せ切らない)+スティンガー。静かな作品なので音楽的な起伏も抑えめに、音は環境音主体で積みます。

**共有テーマ層**(全ショットの冒頭に逐語でコピーしてください。これが無いと別々の人が作った映像に見えます)

```
muted matte world in soft gray-beige tones, minimalist geometric architecture, single warm key light source from above, shallow depth of field, subtle film grain, slow deliberate camera movement, quiet ambient hum with soft resonant tones, no dialogue, no text unless specified
```

**ショット1(0-4秒・cold open)**
```
[共有テーマ層] Extreme close-up of a single drop of deep blue pigment falling in slow motion into a still gray pool of water. The camera holds static at water level. On impact, ripples spread outward in perfect concentric rings, the gray surface tinting faintly blue at the point of contact. Sound: a single soft droplet tone, then near silence.
```

**ショット2(4-9秒・導入)**
```
[共有テーマ層] Top-down wide shot of a vast grayscale puzzle grid made of geometric floor tiles. Camera slowly pushes in. One tile near the center glows and fills with soft blue light, spreading gently to two adjacent tiles. Sound: a low resonant chime, ambient hum continues underneath.
```

**ショット3(9-15秒・ルール提示)**
```
[共有テーマ層] Medium shot at tile height. A stream of blue light and a stream of yellow light glide slowly toward each other across the gray floor from opposite directions. Where they meet, they merge into green, and a section of the floor ahead lowers to reveal a new path. Camera drifts sideways to follow the green light's spread. Sound: two soft tones blending into one warmer chime.
```

**ショット4(15-22秒・エスカレーション)**
```
[共有テーマ層] Wide tracking shot gliding through a taller geometric corridor. Multiple thin streams of red, blue, and yellow light move through channels in the architecture, crossing and merging into orange, purple, and green at several points simultaneously. Camera speed increases slightly but remains smooth, no cuts. The gray environment begins showing more color bleeding into its surfaces. Sound: layered chimes building softly, still no percussion.
```

**ショット5(22-27秒・クライマックス手前で止める)**
```
[共有テーマ層] Camera pulls back and rises to reveal the full scale of the puzzle world from above — a large geometric structure now roughly half-saturated with slowly shifting color, the rest still gray and waiting. The camera holds on this unresolved moment, neither fully colored nor fully gray. Sound: ambient hum swells gently and holds, no resolution chord.
```

**ショット6(27-30秒・スティンガー)**
```
Cut to black. A single drop of color falls from top of frame onto a plain dark surface, spreading into the game's logotype. "Coming soon" appears in small light gray text below the logo, fading in slowly. Sound: single soft droplet tone, then silence.
```

**技術メモ**
- 各ショットは1カメラムーブ・1アクションに絞ってあります。5〜8秒のクリップとして個別生成し、編集で繋ぐ前提です(1本で30秒を通そうとすると崩れます)。
- ショット6のテキストは字幕扱いなので、Veoの学習ロゴ・実在フォントの再現は不安定です。ロゴ差し込みは別途合成する前提で見てください。
- パレット(青→黄→赤の三原色ベース)と環境(グレージュのミニマル建築)はこちらで仮に決めました。ゲーム内の実際の色設計や世界観が違えば、そこだけ言ってもらえればプロンプトを差し替えます。

## voice_lint 

```
voice_lint: PASS — 表層仕様の違反なし
```
