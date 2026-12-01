# Vocablade 美術委託說明

給 AI 繪圖工具或美術人員用的規格和提示詞。提示詞用英文寫，大多數工具對英文的理解比較準。

## 使用方式

1. 每一張圖的提示詞 = 「共用風格段落」+「該素材的描述」+「共用技術要求」。三段都要貼。
2. 先做「第一輪測試」的三張圖。風格對了、三張放在一起看起來是同一個遊戲，再做其他的。
3. 一次只產生一個角色或一隻怪物，不要一張圖塞好幾個。
4. 如果工具支援「參考圖」或「風格參考」，把第一輪選定的那張圖當作之後所有圖的參考，這是維持一致最有效的方法。
5. 提示詞裡不要寫其他遊戲、動畫或畫家的名字，也不要要求模仿特定作品的角色。
6. 使用前確認該工具的條款允許把產生的圖用在商業產品上。

## 共用風格段落

每個提示詞的開頭都貼這一段：

```
Detailed 16-bit style pixel art for a 2D game. Rich, saturated colors with a warm
retro city mood. Clean pixel clusters, soft dithering for shading, a dark outline
around characters, clear light source from the upper left. Consistent pixel size
across the whole image, no blur, no anti-aliasing, no gradients, no text.
```

## 共用技術要求

每個提示詞的結尾都貼對應的一段。

角色和怪物：

```
Single character only, full body, centered, side view. Plain solid magenta
background (#FF00FF) for easy removal. Square image. No shadow on the ground,
no frame, no text, no watermark.
```

背景：

```
Wide landscape scene with no characters. The bottom quarter is an empty flat
floor where characters will stand. No text, no signs with readable letters,
no watermark.
```

圖示：

```
Single object, centered, three-quarter view, bold readable silhouette. Plain
solid magenta background (#FF00FF). Square image. No text, no frame.
```

## 檔案規格

- 格式：PNG。角色、怪物、圖示要去背成透明。
- 角色和怪物：正方形，輸出 1024×1024 以上，角色佔畫面高度約八成。
- 玩家角色一律面向右邊，怪物一律面向左邊。
- 背景：橫式，寬高比約 5:2，輸出寬度 1600 以上。
- 圖示：正方形，輸出 512×512 以上。
- 檔名用小寫英文和底線，例如 `hero_accountant_idle.png`、`monster_typo_slime.png`、`bg_floor1.png`、`icon_coffee.png`。

## 第一輪結果（2026-12-01）

三張測試圖已通過。第二輪起，角色、怪物、圖示的底色預設改用亮綠色（#00FF00），綠色系的主體才用洋紅色，因為紫色主體配洋紅底不好去背。組好的完整提示詞在 `ART_PROMPTS_ROUND2.md`。

## 第一輪測試（先做這三張）

### 1. 玩家角色：會計師

```
A young office accountant turned adventurer, facing right, standing ready.
Short dark hair, round glasses, an orange jacket over a white shirt, a white
scarf, dark blue trousers, sturdy boots. Holding a long sword shaped like a
fountain pen with a golden nib. Calm, confident expression.
```

### 2. 怪物：錯字史萊姆

```
A round purple slime monster, facing left. Its jelly body has scrambled
letter-shaped bubbles floating inside. Two big cartoon eyes, a wobbly grin,
small ink drips at the bottom. Cute but mischievous.
```

### 3. 背景：第 1 層

```
A lively retro shopping street at golden hour. Brick shop fronts with awnings,
hanging lanterns, potted plants, utility poles and wires, a vending machine,
a parked scooter. Warm sunlight and long shadows.
```

## 完整素材清單

### 玩家角色（3 個）

每個角色先做站立姿勢。之後補攻擊（揮劍）和受傷（後仰）兩個姿勢，描述相同，只改最後一句動作。

會計師：見第一輪測試。

交易員：

```
A sharp-looking trader turned adventurer, facing right, standing ready.
Slicked-back hair, a loosened red tie, a dark vest over a rolled-sleeve shirt,
a gold wristwatch. Holding two short blades shaped like rising chart arrows.
Bold, risk-taking grin.
```

稽核員：

```
A meticulous auditor turned adventurer, facing right, standing ready.
Neat bob haircut, a long navy coat, a large shield shaped like a clipboard
folder on one arm, a magnifying glass mace in the other hand. Serious,
watchful expression.
```

### 一般怪物（10 隻）

錯字史萊姆：見第一輪測試。

報表蟲：

```
A fat green caterpillar monster made of stacked spreadsheet pages, facing
left. Grid lines on its segments, tiny reading glasses, a mouth chewing paper.
```

加班惡靈：

```
A tired pale-blue ghost monster, facing left. Dark circles under its eyes,
a loosened necktie, holding a paper coffee cup, a glowing desk-lamp halo above
its head.
```

會議泥沼怪：

```
A brown mud blob monster, facing left. Office chairs and sticky notes half
sunk in its body, a projector-screen-shaped mouth, sleepy eyes.
```

逾期帳款怪：

```
A red imp monster, facing left. It carries a huge unpaid bill scroll on its
back and wears an old alarm clock as a helmet. Angry eyebrows, sharp teeth.
```

匯損幽靈：

```
A teal ghost monster, facing left. Coins of different sizes swirl around it
and slip through its fingers. A zigzag line pattern runs down its body.
```

預算超支獸：

```
A chubby orange beast monster, facing left. A burst piggy bank for a belly,
coins spilling out, small horns, a greedy smile.
```

文法石像：

```
A grey stone golem monster, facing left. Carved punctuation marks on its
chest, cracks glowing blue, moss on its shoulders. Heavy and slow looking.
```

對帳差異鬼：

```
A two-headed purple ghost monster, facing left. Each head looks at a different
ledger book and they disagree with each other. One small glowing question mark
shape floats between them.
```

零用金小偷：

```
A small raccoon thief monster, facing left. An eye mask, a striped shirt,
a little cash box under one arm, coins falling behind it. Sneaky pose.
```

### 魔王（3 隻）

畫面要比一般怪物大而有壓迫感。

月結魔王：

```
A towering dark-blue demon boss, facing left. A giant calendar page for a
chest plate with the last day circled in red, a crown made of pens, chains
of receipts wrapped around its arms. Imposing.
```

稽核魔王：

```
A tall armored inspector boss, facing left. Black and gold armor, a cape made
of long paper scrolls, one huge glowing magnifying-glass eye, a rubber-stamp
hammer in its hand. Cold and severe.
```

最終魔王（九百分巨龍）：

```
A huge golden dragon boss, facing left. Its scales are shaped like open book
pages, glowing letters drift from its mouth like fire, a crown on its head,
wings spread. Majestic final boss.
```

### 戰鬥背景（3 張）

第 1 層：見第一輪測試。

第 2 層：

```
Inside a tall office building at dusk. Rows of desks with glowing monitors,
tall windows showing an orange skyline, filing cabinets, a water cooler,
potted plants, hanging ceiling lights.
```

第 3 層：

```
A grand underground bank vault at night. A giant round vault door, stacks of
gold bars and ledgers, brass pipes, green banker lamps, deep blue shadows
with warm gold highlights.
```

### 道具圖示（14 個）

每個圖示一張。描述前面加上 `A game item icon:`。

- 計算機：`an old pocket calculator with glowing green digits`
- 熬夜咖啡：`a steaming paper coffee cup with a lid`
- 護身符：`a red cloth charm pouch with a gold cord`
- 連擊手套：`a pair of orange boxing gloves`
- 急救包：`a white first-aid box with a red cross`
- 資料夾盾牌：`a sturdy blue file folder shaped like a shield`
- 放大鏡：`a brass magnifying glass`
- 吸血鋼筆：`a dark red fountain pen with a drop of ink on the nib`
- 金算盤：`a small golden abacus`
- 速讀眼鏡：`a pair of round glasses with a blue lens glow`
- 核章重槌：`a heavy wooden rubber-stamp hammer with red ink`
- 鳳凰羽毛：`a glowing orange phoenix feather`
- 荊棘筆記：`a notebook wrapped in thorny vines`
- 口袋字典：`a thick little pocket dictionary with a ribbon bookmark`

### 地圖節點圖示（6 個）

描述前面加上 `A simple game map icon:`。

- 戰鬥：`two crossed swords`
- 菁英戰：`a horned skull`
- 魔王：`a spiked crown`
- 商店：`a small shop stall with a striped awning`
- 休息處：`a small cozy campfire, bright orange and yellow flames over a neat pile of crossed logs ringed with a few stones`（休息處可以休息也可以鍛鍊，所以用營火，不用茶杯）
- 事件：`a glowing mystery box`

### App 圖示

```
A mobile game app icon: a bold golden letter V, where the right stroke of the
V is a gleaming steel sword blade with a golden fountain-pen nib as its tip.
A short bright red slash streak crosses behind the V. Dark teal background.
Simple, strong, readable at very small sizes. Square image with no rounded
corners.
```

## 做完之後

把圖交給負責程式的人（或 Claude）。需要一起提供：

- 每張圖對應清單裡的哪一項。
- 哪些圖你覺得風格不一致，想重做。

圖放進專案的 `game/art/` 資料夾，遊戲會改成優先讀取圖片，找不到圖時才用程式畫的替代圖。
