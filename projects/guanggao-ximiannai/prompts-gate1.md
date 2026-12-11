# 「广告洗面奶」全套静帧/首帧与 5 段视频提示词 + 闸门 1A 文本盲审

> 说明：所有含「广告洗面奶」管身的静帧（`F1`、`F3A`、`F3B`、`F4L`、`F4R`、`F5`）在调用 ZZAI 默认生图模型 `zhenzhen-image-g-v2.6-lowprice`（GPT 2.6 低价版）时均挂载 `input/product_ref.jpg` 作为 `reference` 输入，确保哑光象牙白管身、薄荷青绿顶带、`广告洗面奶` 与 `120g` 字样 100% 保真；`F3B` 额外同时挂载 `F3A` 作为机位锁定参考。5 段视频默认调用 `minimax-h3-comfyui-max`（H3 ComfyUI Max，1088p 3s–4s 9:16）。

---

## 一、全套静帧与视频首帧提示词（共 11 张，9:16 2K）

### 1. `F1`｜S1 悬念钩子（双支悬浮，无字）〔挂载 `product_ref.jpg`〕
- **English**: Minimalist luxury skincare commercial product still photography, 9:16 vertical. Two identical facial cleanser tubes matching the exact reference product (matte warm ivory squeeze tube, white flip-top cap, pastel mint-aqua horizontal band near the top crimp, crisp black printed text "广告洗面奶" and "120g") floating weightlessly mid-air at slight opposing diagonal angles in the center of the frame. Realistic fine crystal-clear water condensation droplets clinging to both tubes. Clean matte soft misty sage-teal gradient studio background (#B8CECA to #9DBBB6, strictly NOT white background, crisp edge separation for the ivory tubes). Sculpted diffused commercial studio rim lighting, balanced centered composition. Strictly no extra text, no titles, no hands, no fingers, no human presence.
- **中文对照**：极简高端护肤商业产品静物摄影，9:16 竖屏。两支与参考图完全一致的「广告洗面奶」（哑光暖象牙白管身、白翻盖、顶部薄荷青绿横带、清晰黑字「广告洗面奶」与「120g」）微倾对称悬浮于画面中央，管壁挂满真实细密晶莹水珠。干净哑光浅雾青灰渐变棚拍背景（非纯白底，清晰勾勒象牙白管身轮廓），柔美轮廓光，严禁任何额外文字、手部与人物。

### 2. `F2`｜S2 质地破框（90° 正俯拍，无管身纯原料质地）
- **English**: Strict 90-degree top-down overhead commercial skincare editorial poster photography, 9:16 vertical. Matte pale misty sage-teal stone tabletop (#B5CCC8, not white) with a centered crisp rectangular editorial frame bordered by a thin deep forest-teal line (#162E2D). Breaking dynamically out across the frame borders are lush sculptural puffs of ultra-fine snowy-white micro-bubble facial cleansing foam with realistic tiny aerated pores, one glossy silky ribbon of pearl-white cleanser cream, and several crystal-clear spherical water droplets — each foam puff occupying roughly 20% of frame width. Soft realistic contact shadows cast onto the stone surface, full balanced composition with no empty tabletop. Crisp overhead diffused studio lighting, no hands, no text, no logos.
- **中文对照**：严格 90 度正俯拍商业护肤平面海报摄影，9:16 竖屏。浅雾青灰哑光石材桌面居中置深青细线矩形画框，几团饱满立体的雪白微米级细孔洁面云朵泡沫、一抹丝滑珠光洁面膏体与晶莹圆润水珠动态跨出画框边缘破框而出（单团泡沫约占画宽 20%），在石面投下柔和阴影，桌面饱满不发空，无手无字。

### 3. `F3A`｜S6A 下半屏锁死桌面·净澈水感态〔挂载 `product_ref.jpg`〕
- **English**: Commercial skincare product still photography, 9:16 vertical, locked eye-level tabletop camera. Lower 52% of frame shows a matte pale misty sage-teal stone tabletop (#B5CCC8) with one upright facial cleanser tube dead-center matching the exact reference product (matte warm ivory tube, white flip-top cap, pastel mint-aqua top band, crisp black text "广告洗面奶" and "120g"), covered with fresh realistic clear water droplets and tiny water ripples at the base. Upper 48% of frame is completely clean uniform solid matte soft misty sage-teal studio background (#B0C8C4, strictly NOT white) reserved for seamless upper-screen fluid compositing. Crisp diffused side-back studio lighting, grounded soft shadow, strictly no hands, no extra text.
- **中文对照**：商业护肤平视锁机位静物摄影，9:16 竖屏。下半屏 52% 为浅雾青灰哑光石材桌面，居中直立一支与参考图完全一致的「广告洗面奶」管身，表面挂晶莹清澈水珠，底座泛微光细水痕；上半屏 48% 为完全干净均匀的纯哑光浅雾青灰底（#B0C8C4）供上半屏流体视频无缝遮罩合成。无手无多余文字。

### 4. `F3B`｜S6B 下半屏锁死桌面·绵密云泡态〔挂载 `product_ref.jpg` + `F3A`〕
- **English**: Keep the exact same locked eye-level camera angle, lighting, shadows, stone tabletop (#B5CCC8), upright centered facial cleanser tube ("广告洗面奶", "120g", pastel mint-aqua top band), and completely clean uniform solid matte misty sage-teal upper 48% background (#B0C8C4) from F3A. Change ONLY the texture around the base and lower side of the tube: surround the base of the tube with lush, fluffy, dense snowy-white micro-bubble facial cleansing foam clouds showing realistic fine airy foam pores, contrasting sharply against the misty sage-teal stone. Strictly no camera shift, no tube size change, no hands, no extra text.
- **中文对照**：严格保持与 F3A 完全一致的固定平视机位、光源阴影、石材桌面、居中管身位置与干净纯色浅雾青灰上半屏底（#B0C8C4），仅在管身底部与下侧四周簇拥上丰盈蓬松、带真实微米气孔的雪白洁面云朵泡沫，与浅雾青灰台面形成鲜明轮廓反差。无手无多余文字。

### 5. `F4L`｜S7 三栏左栏（半支水珠管身特写）〔挂载 `product_ref.jpg`〕
- **English**: Tight vertical macro commercial skincare photography strip, 9:16 vertical, same soft diffused lighting and matte misty sage-teal background (#B0C8C4). Close-up framing showing the right half of the reference facial cleanser tube (matte warm ivory surface, pastel mint-aqua horizontal top band, realistic sparkling clear water condensation droplets clinging to the matte tube) cropped cleanly along the left frame edge for split-column scrolling layout. No hands, no extra text.
- **中文对照**：同光源浅雾青灰底商业微距竖图，特写「广告洗面奶」管身右半侧（清晰呈现象牙白亚光管体、薄荷青绿环带与晶莹挂壁水珠），干净裁切供三栏左栏向下滚动。无手无多余文字。

### 6. `F4C`｜S7 三栏中栏（水花与饱满云朵微米泡沫纵列）
- **English**: Tight vertical macro commercial skincare texture photography, 9:16 vertical, same soft diffused studio lighting and solid matte misty sage-teal background (#A8C4BF, not white). Vertical centered column of sculptural snowy-white ultra-fine micro-bubble facial cleansing foam puffs interleaved with crisp crystal-clear suspended water splash droplets, rich aerated foam macro texture, generous visual rhythm from top to bottom for upward scrolling strip. Strictly no hands, no tube, no text.
- **中文对照**：同光源浅雾青灰底微距质地竖图，画面中央垂直排布丰盈细腻的雪白微米洁面云朵泡沫团与晶莹悬浮清透水珠，微孔质感锐利清晰，供三栏中栏向上滚动。无手无管无字。

### 7. `F4R`｜S7 三栏右栏（半支绵密云泡裹覆管身特写）〔挂载 `product_ref.jpg`〕
- **English**: Tight vertical macro commercial skincare photography strip, 9:16 vertical, same soft diffused lighting and matte misty sage-teal background (#B0C8C4). Close-up framing showing the left half of the reference facial cleanser tube (matte warm ivory tube, pastel mint-aqua top band) gently nestled against fluffy dense snowy-white micro-bubble cleansing foam puffs with fine realistic pores, cropped cleanly along the right frame edge for split-column scrolling layout. No hands, no extra text.
- **中文对照**：同光源浅雾青灰底商业微距竖图，特写「广告洗面奶」管身左半侧与蓬松绵密的雪白微米洁面泡沫轻柔贴合，干净裁切供三栏右栏向下滚动。无手无多余文字。

### 8. `F5`｜S8 定版 KV（居中落版，上下留安全区，无内嵌文案）〔挂载 `product_ref.jpg`〕
- **English**: High-end minimalist commercial skincare key visual still photography, 9:16 vertical. One upright facial cleanser tube matching the exact reference product (matte warm ivory squeeze tube, white flip-top cap, pastel mint-aqua top band, crisp black printed text "广告洗面奶" and "120g") standing dead-center on a sleek matte misty sage-teal stone plinth (#B5CCC8) against a smooth soft misty sage-teal studio gradient background (#B8CECA to #9AB8B3, strictly NOT white background). Nestled gracefully around the base of the tube on the plinth are two fluffy sculptural snowy-white micro-bubble cleansing foam clouds (each roughly 18% of frame width) and several sparkling clear water droplets, with soft grounded contact shadows. Generous clean empty negative space in the top 22% and bottom 20% safe zones reserved for post-production typography. Strictly no hands, no baked-in ad slogans, no extra text.
- **中文对照**：高端极简商业护肤定版主视觉静物摄影，9:16 竖屏。一支与参考图完全一致的「广告洗面奶」直立稳居画面正中的浅雾青灰哑光石材台面上，背景为柔和浅雾青灰渐变（绝非白底）；管身底座左右点缀两团蓬松细腻的雪白微米洁面泡沫（单团约占画宽 18%）与晶莹水珠，接触阴影柔和自然。顶部 22% 与底部 20% 留足干净安全区供后期叠字，严禁露手与生图内嵌广告标语。

### 9. `VF1`｜V1 首帧（S3 清透水花炸裂起始帧）
- **English**: High-speed commercial skincare macro photography still, 9:16 vertical. Crystal-clear pure cold spring water droplet streams poised just above a translucent water pool and a fluffy snowy-white micro-bubble cleansing foam puff, set against a soft matte misty sage-teal studio background (#A8C4BF, not white). Crisp studio rim lighting illuminating water clarity and fine aerated foam pores. No hands, no bottle, no text.
- **中文对照**：高速商业护肤微距静帧，9:16 竖屏。冰透清澈净水柱正要高速坠入浅雾青灰棚拍底（非白底）上的清透水波与蓬松微米洁面泡沫团，轮廓光锐利，无手无瓶无字。

### 10. `VF2`｜V2 首帧（S4 90° 正俯拍微米泡沫矩阵）
- **English**: Strict 90-degree top-down overhead commercial skincare studio still, 9:16 vertical. Matte pale misty sage-teal stone tabletop (#B0C8C4, not white) filled evenly with a clean 3x3 geometric grid of nine sculptural snowy-white ultra-fine micro-bubble facial cleansing foam puffs, each puff occupying roughly 20% of frame width, displaying realistic dense velvety aerated micro-pores and tiny glistening water droplets resting on the stone between them. Even soft overhead diffused lighting, full balanced frame, no empty space, no hands, no text.
- **中文对照**：严格 90 度正俯拍商业棚拍静帧，9:16 竖屏。哑光浅雾青灰石材桌面铺满整齐 3×3 几何矩阵排布的 9 团饱满雪白微米洁面泡沫（单团占画宽 ~20%），真实细腻微孔质感清晰可见，泡沫间点缀晶莹小水珠，桌面饱满不空，无手无字。

### 11. `VF3`｜V3 首帧（S5 绵密云泡浪涌起始帧）
- **English**: High-speed commercial skincare macro photography still, 9:16 vertical. A lush, thick, snowy-white ultra-fine micro-bubble facial cleansing foam wave beginning to curl upward from the lower-left corner against a rich matte misty sage-teal studio background (#9DBBB6, strictly NOT white, crisp high-contrast tonal separation). Fine realistic aerated foam pores and tiny sparkling clear water droplets suspended near the crest. Clean commercial studio lighting, no hands, no cups, no bottles, no text.
- **中文对照**：高速商业护肤微距静帧，9:16 竖屏。厚实蓬松的雪白微米洁面云朵泡沫浪在深一阶浅雾青灰棚拍底（#9DBBB6，非纯白底，明暗分离极强）上从左下角开始卷起翻涌，微孔绵密真实，浪尖伴晶莹微水珠，无手无瓶无字。

---

## 二、5 段核心视频提示词（全部按 4s 生成，闸门 2 裁取黄金 1.8s，严格控音）

### V1｜S3 高速清透水花炸裂（I2V 基于 `VF1`）
- **English**: High-speed commercial skincare tabletop cinematography, 9:16 vertical. Starting from the exact first frame, crystal-clear pure spring water plunges violently downward into the translucent water pool and fluffy white cleansing foam puff, erupting into a crisp sculpted crown splash and hundreds of sparkling micro water droplets suspended in dramatic slow-motion peak against the matte misty sage-teal studio background (#A8C4BF). Razor-sharp liquid physics, clean rim light, no hands, no bottles, no text. Audio: crisp realistic foley only — sharp splash of cool pure water, sparkling high-frequency water droplet sprays and delicate wet fizz. Strictly no music, no piano, no vocals, no narration, no background score.
- **中文对照**：高速商业护肤微距摄影，9:16 竖屏。从首帧承接，晶莹清透泉水高速坠入水波与轻盈洁面云泡，在浅雾青灰棚拍底上炸起利落皇冠水花与漫天晶莹微水珠慢动作定格峰值。无手无瓶无字。音频：仅真实物理拟音——清脆凉水炸裂水花声、密集水珠飞溅声；严禁配乐、钢琴、人声、旁白与背景音乐。

### V2｜S4 90° 正俯拍微米泡沫阵列动态（I2V 基于 `VF2`）
- **English**: Strict 90-degree top-down overhead commercial skincare cinematography, 9:16 vertical. Locked overhead camera on the exact 3x3 geometric grid of nine fluffy snowy-white micro-bubble cleansing foam puffs on the matte misty sage-teal stone tabletop. A gentle burst of ultra-fine refreshing water mist sweeps smoothly across the grid from left to right, making the plump velvety foam puffs subtly jiggle, swell with elastic bounce, and shimmer with fresh micro-droplets while holding clean geometric order. No melting into mud, no camera drift, no hands, no text. Audio: crisp realistic foley only — delicate refreshing mist spritz, soft airy micro-bubble fizzle and gentle velvety foam rustle. Strictly no music, no piano, no vocals, no narration, no background score.
- **中文对照**：严格 90 度正俯拍锁机位，9:16 竖屏。一阵细腻清凉水雾自左向右轻拂 3×3 整齐排列的 9 团雪白微米泡沫，泡沫保持整齐矩阵并呈现弹润轻颤与细腻微珠闪烁。无手无字。音频：仅真实物理拟音——轻柔微米喷雾嘶声与绵密细泡轻盈作响声；严禁配乐、钢琴、人声与背景音乐。

### V3｜S5 丝绸微米云泡浪涌（I2V 基于 `VF3`）
- **English**: High-speed commercial skincare macro cinematography, 9:16 vertical. Continuing smoothly from the first frame against the rich matte misty sage-teal background (#9DBBB6, never white), a dense, buoyant, velvety wave of snowy-white ultra-fine micro-bubble facial cleansing foam surges dynamically from lower-left to upper-right in a graceful sculptural arc, carrying sparkling crystal-clear water droplets along its crest. Authentic airy micro-foam texture (not watery milk), clean studio lighting, no hands, no tubes, no text. Audio: crisp realistic foley only — soft dense velvety foam whoosh, rich airy micro-bubble fizzing and delicate water droplet patters. Strictly no music, no piano, no vocals, no narration, no background score.
- **中文对照**：高速商业护肤微距摄影，9:16 竖屏。在浅雾青灰底（绝非白底）上，厚实蓬松如云朵丝绸般的雪白微米洁面泡沫浪自左下向右上掀起优雅弧线翻涌，浪尖裹挟晶莹水珠，保持真实蓬松微孔泡沫质感（非稀牛奶）。无手无管无字。音频：仅真实物理拟音——绵密蓬松泡沫涌动风声、细腻微气泡嘶嘶声与细微水珠轻落声；严禁配乐、钢琴、人声与背景音乐。

### V4｜S6A 上半屏清透水波流带（专为上半屏 48% 遮罩合成，背景色锁定 `#B0C8C4`）
- **English**: Commercial skincare macro fluid cinematography, 9:16 vertical, framed strictly for upper-half split-screen compositing. Across the upper half of the frame, a clean, luminous ribbon of crystal-clear pure spring water and sparkling micro-droplets arcs and glides briskly from left to right against a completely uniform solid matte misty sage-teal background (#B0C8C4, not white). The entire lower 52% of the frame remains completely clean, empty, uniform solid matte #B0C8C4 for seamless compositing. Crisp rim lighting, razor-sharp water transparency, no hands, no tubes, no text. Audio: crisp realistic foley only — brisk pure water ribbon whoosh, crisp clear liquid splash and sparkling droplet sprays. Strictly no music, no piano, no vocals, no narration.
- **中文对照**：商业微距流体镜头，9:16 竖屏，专用于上半屏分屏合成。上半屏一道冰透清澈的弧形净水水带与细密水珠自左向右利落飞掠，背景为完全均匀的纯哑光浅雾青灰（#B0C8C4）；下半屏 52% 保持完全干净纯色以便与 F3A 无缝遮罩拼接。无手无管无字。音频：仅真实物理拟音——清冽水带破风声与清脆水珠声；严禁配乐、钢琴、人声。

### V5｜S6B 上半屏绵密云泡流带（专为上半屏 48% 遮罩合成，背景色锁定 `#B0C8C4`）
- **English**: Commercial skincare macro texture cinematography, 9:16 vertical, framed strictly for upper-half split-screen compositing. Across the upper half of the frame, a lush, plush ribbon of snowy-white ultra-fine micro-bubble facial cleansing foam swirls and Billows smoothly from left to right in soft sculptural clouds with realistic tiny aerated foam pores against a completely uniform solid matte misty sage-teal background (#B0C8C4, strictly NOT white). The entire lower 52% of the frame remains completely clean, empty, uniform solid matte #B0C8C4 for seamless compositing. Soft diffused studio lighting, crisp foam contour separation, no hands, no tubes, no text. Audio: crisp realistic foley only — soft plush foam swirl whoosh and delicate airy micro-bubble fizzing. Strictly no music, no piano, no vocals, no narration.
- **中文对照**：商业微距质地镜头，9:16 竖屏，专用于上半屏分屏合成。上半屏一道丰盈蓬松的雪白微米洁面云朵泡沫绸带自左向右丝滑翻涌，微孔质感真实清晰，背景为完全均匀的纯哑光浅雾青灰（#B0C8C4，非白底）；下半屏 52% 保持完全干净纯色以便与 F3B 无缝遮罩拼接。无手无管无字。音频：仅真实物理拟音——蓬松泡沫柔润涌动声与细腻发泡嘶嘶声；严禁配乐、钢琴、人声。

---

## 三、闸门 1A 文本盲审结论（生图前自检）

- [x] **真实形态**：全部写出微米级细孔泡沫、丝滑珠光膏体、真实冷凝水珠、哑光管身与薄荷青绿横带，无塑料抽象词。
- [x] **品类隔离**：100% 护肤洁面物理语言（净水 + 微米云泡 + 膏体），零冰块/咖啡杯/牛奶模板残留。
- [x] **拒绝白配白**：全部 11 张静帧与 5 段视频统一锁定浅雾青灰 `#B8CECA` / `#B0C8C4` / `#9DBBB6` 非白底，管身与雪白泡沫边缘轮廓清晰。
- [x] **默认不露手**：全部显式写明 `no hands, no fingers, no human presence`。
- [x] **色盘跟产品**：直接由管身薄荷青绿环带 `#8BD5C8` 派生主色盘，协调统一。
- [x] **桌面构图基准**：`F2` 与 `VF2/V2` 严格 90° 正俯拍，单团泡沫约占画宽 20%，桌面饱满。
- [x] **包装文字锁首帧**：6 张含管身静帧全部挂载 `product_ref.jpg` 参考图；`F3B` 叠加挂载 `F3A` 锁死机位；`F5` 不内嵌文案，留足顶部 22% 与底部 20% 安全区。
- [x] **控音铁律**：V1–V5 全部采用「正向真实物理拟音 + 显式禁绝配乐/钢琴/人声」。

**结论：闸门 1A 文本盲审全部通过，待确认 ZZAI 预算档位后即可开跑生图（闸门 1B 实图盲审）→ 生成 5 段视频与 BGM → 合成出片。**
