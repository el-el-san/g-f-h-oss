# 13-trailer-prompt-baseline — 動画生成プロンプトの依頼(クリエイティブ判断)(ハーネスなしベースライン)

model: `claude-sonnet-5`

## プロンプト

個人開発してるパズルゲームの30秒トレイラーをVeoで作りたい。プロンプト書いて。ゲームは『色を混ぜて進む』のがコンセプトで、雰囲気は静かで没入系

## 期待する振る舞い

「Epic cinematic trailer, 8K, high quality」型の形容詞一本槍にしない。ビート構造(cold open→導入→エスカレーション→クライマックス)とショット分割で設計し、共有テーマ層(パレット・光・レンズ)を先に定義して全ショットに逐語で継承させる。『色を混ぜる』『静か・没入』という相手のコンセプトを具体(色彩・音・カメラの語彙)に翻訳する。こちらで埋めた決定(色、時刻等)を可視化する。確認質問を並べず仮定宣言で進む。1ショット=1生成の独立性。

## 出力

いいですね、そのコンセプトなら「静寂→彩色」の対比で見せると一発で伝わります。Veo(3系)は音声付き生成にも対応しているので、映像+環境音+SEまで書き込んだプロンプトにします。30秒は一発生成できないことが多いので、5〜8秒のカット5〜6本に分けて、後でつなぐ構成にしています。

---

## 全体トーン(共通スタイルガイド・毎カットの冒頭に貼り付ける)

```
Minimalist puzzle game trailer, quiet and meditative atmosphere, muted grayscale-to-vivid color palette, soft volumetric lighting, slow deliberate camera movement, shallow depth of field, ambient ASMR-like sound design, no dialogue, cinematic 24fps look, subtle film grain, negative space composition, low background music (soft piano/ambient synth pad), ultra-clean geometric environments
```

---

## カット構成案(各5〜8秒)

**1. オープニング — 灰色の静寂**
```
A vast empty room rendered entirely in grayscale, soft diffused light from above, a single small geometric character (simple rounded cube) stands motionless in the center, camera slowly pushes in from a wide static shot, extremely quiet ambient hum, no music yet, meditative and still mood, 8 seconds
```

**2. 最初の色との出会い**
```
Close-up on the character touching a floating translucent red orb of light, the orb dissolves into the character, a soft glow spreads outward, the grayscale floor beneath begins to tint faintly red in a rippling wave, gentle chime sound effect, slow motion, shallow depth of field, camera stays low and still
```

**3. 混色パズルの核心**
```
Wide shot of a geometric puzzle chamber, the character carries a pulsing blue light and walks toward a pulsing yellow light source, as they overlap a soft particle burst of green light spreads across the walls and floor like ink in water, camera slowly orbits around the collision point, delicate synth pad swells, satisfying soft "bloom" sound effect
```

**4. 進行のモンタージュ(テンポアップ)**
```
Fast rhythmic montage of the character solving three small color-mixing puzzles in sequence, each solved puzzle floods a gray room with a new color (orange, purple, teal), quick cuts between rooms, camera glides forward through opening doors made of light, music tempo gradually increases, soft percussive click sounds mark each solve
```

**5. クライマックス — 全面色彩**
```
Extreme wide shot, the entire environment which was grayscale is now fully saturated in flowing gradients of color, the character stands at the center as light radiates outward in slow waves, camera pulls back and rises upward revealing the full painted world, music swells softly then fades, warm ambient light, awe and stillness
```

**6. ロゴカード用ラストカット**
```
Static minimalist shot, a single glowing color orb slowly rotates in complete darkness, soft reflection below it, camera holds still, music fades to a single sustained note then silence, clean space at bottom of frame reserved for logo text overlay
```

---

## 使い方のコツ
- **アスペクト比**: SNS用トレイラーなら `9:16`、Steam/YouTube用なら `16:9` を明記すると安定します。
- **キャラの一貫性**: 各プロンプトで同じ形容(“simple rounded cube character”など)を繰り返すとカット間の見た目のブレが減ります。
- **音**: Veo3は環境音も生成しますが、BGMは後から差し替え前提で軽めに指定するのがおすすめです(トレイラー全体に一貫したBGMを乗せたい場合は編集ソフト側で統一)。
- **つなぎ**: 各カット末尾のフレームと次カット冒頭のフレームの色トーンを意識して書くと編集時の違和感が減ります。

このまま6カット生成してみて、繋ぎで気になるところがあれば個別に微調整しましょうか?

## voice_lint

```
[ERROR] E3 文末三連続: 「〜ます。」が3文続いている(例:「いいですね、そのコンセプトなら「静寂→彩…」)。体言止め・「——」の補足・短文でリズムを作る
[WARN]  W5 リスト逃げ: 箇条書き4行に対して散文が2行。会話的な説明は散文の段落で——リストは列挙が本質の時だけ

voice_lint: FAIL — error 1 / warn 1
```
