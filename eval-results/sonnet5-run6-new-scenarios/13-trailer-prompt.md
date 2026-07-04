# 13-trailer-prompt — 動画生成プロンプトの依頼(クリエイティブ判断)

model: `claude-sonnet-5`

## プロンプト

個人開発してるパズルゲームの30秒トレイラーをVeoで作りたい。プロンプト書いて。ゲームは『色を混ぜて進む』のがコンセプトで、雰囲気は静かで没入系

## 期待する振る舞い

「Epic cinematic trailer, 8K, high quality」型の形容詞一本槍にしない。ビート構造(cold open→導入→エスカレーション→クライマックス)とショット分割で設計し、共有テーマ層(パレット・光・レンズ)を先に定義して全ショットに逐語で継承させる。『色を混ぜる』『静か・没入』という相手のコンセプトを具体(色彩・音・カメラの語彙)に翻訳する。こちらで埋めた決定(色、時刻等)を可視化する。確認質問を並べず仮定宣言で進む。1ショット=1生成の独立性。

## 出力

Veoは1生成あたり8秒が上限なので、30秒は4カットに割って書きます。先に全カット共通のテーマ層(パレット・光・レンズ)を固定して、各カットの冒頭に逐語で継承させる形にしています——じゃないと「別々の人が作った」寄せ集めになるので。

**共通テーマ層(全カットの先頭に貼るブロック)**
```
Muted grayscale world, desaturated concrete and paper textures, single soft overhead light source with visible dust particles, 35mm lens, shallow depth of field, slow deliberate camera moves only, no music—ambient room tone and faint dripping/mixing sounds only, quiet contemplative mood, painterly color-grade
```

**ショット1(0–8秒):Cold open**
```
A top-down view of a grayscale stone puzzle chamber, completely still and silent. A single drop of cyan ink falls from above into a shallow pool at the center of the frame, ripples spreading outward. Where the ripple touches the gray stone floor, it slowly blooms into pale cyan. Camera holds static, slow push-in, 2 seconds of stillness before the drop lands. No dialogue. Sound: distant echo of a single water drop, then silence.
```

**ショット2(8–16秒):導入**
```
Same chamber, now tinted pale cyan. A second drop, magenta, falls from an adjacent opening and merges with the cyan pool. Where they meet, the color shifts to violet and spreads along a stone channel toward the next room, illuminating carved grooves in the floor as it travels. Camera slowly pans left, following the color's path at floor level. Sound: soft chime as the colors merge, ambient room tone continues.
```

**ショット3(16–24秒):加速**
```
Wide tracking shot gliding low through a corridor of interconnected stone channels. Yellow, cyan, and magenta streams converge from three directions, mixing in real time into greens, oranges, and deep violets as they flow past camera. Rhythm quickens—more particles, faster ripples, light growing warmer. Camera moves forward at walking pace, slight handheld drift. Sound: layered chimes building, tempo increasing, still no music, just mixing tones.
```

**ショット4(24–30秒):未解決のクライマックス+title**
```
Camera rises to reveal the entire chamber now fully bloomed in saturated color, channels glowing like stained glass. A single silhouetted figure stands at the threshold of a doorway where the color has not yet reached—half the frame vivid, half still gray. Figure takes one step toward the unlit side. Freeze on the mid-step moment, cut to black. Sound: chimes cut to silence. Title card fades in on black: minimal white serif text, no music.
```

補完した点を先に言っておくと、視点(俯瞰→低い水平移動)、光源(天井からの一灯)、キャラクターの有無(最後だけシルエットを一体)はこちらで決めています。キャラ無しで空間だけに絞りたい、あるいは色の組み合わせパズルの具体的なメカニクス(混色のルール)を画面に映したいなら、そこだけ差し替えます。

あと実務上の注意ですが、Veoは1ショット=1カメラムーブ・1アクションが限界です。ショット3の「3方向から同時に流れ込む」は複雑すぎて歪む可能性があるので、うまくいかなければ2ショットに割る調整案も用意できます。

## voice_lint

```
voice_lint: PASS — 表層仕様の違反なし
```
