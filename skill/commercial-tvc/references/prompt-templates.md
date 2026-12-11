# 全参数化商业片提示词模板库（Prompt Templates v2）

> **设计原则**：主提示词模板中**禁止保留任何具体品牌或单一品类例子**（无喜茶/瑞幸/茶百道硬编码），所有可变项一律写成 `{{param}}` 槽位；跨品类实操范例独立放在文末「外置示例库」，按 `{{material_profile}}` 按需查阅。

---

## 模板 #1｜逐帧拆解新参考片（仅抽象骨架，不混入目标品牌）

```text
这是我保存的一条商业参考视频：{{reference_video_path}}。
先只做结构分析、暂不生成图片或视频，也先不要套入任何具体品牌，请帮我输出一份「去品牌化、去品类化」的完整拆解：

1. 抽帧拼出「全片分镜总览图」与「关键转场逐帧放大图」，标注每一幕的起止时间码与精确帧数（注明原片帧率）。
2. 结构化拆解：全片共分几幕、每幕的视觉职责、主体切换方式（双品切换 / 单品双态切换 / 无切换）、精确转场做法（线性擦除帧数 / 文字滑出帧数 / 电梯换态帧数 / 动态模糊甩屏帧数 / 硬切）以及节奏特征（估计 BPM 与重拍切点）。
3. 明确动静分工：哪些坑位必须交由 {{video_backend}} 生成高质感 {{dynamic_focus}} 动态，哪些坑位用 {{still_resolution}} 静帧 + 代码合成保住 Logo、文字与节奏零变形。
4. 输出一份品牌中立的节拍骨架 JSON（含 scene_id、start_sec、duration_sec、role、asset_type、transition_in），待下一步结合目标产品档案再做映射。
```

---

## 模板 #2｜Stage 1 品牌定调、BGM 拍点与字体确认（先过 1A，再进 1B 出图）

```text
【Stage 1A｜零出图成本定调（先确认再出图）】
基于剪辑包 {{pack_id}}（画幅 {{aspect_ratio}}，目标引擎：代码合成 + {{video_backend}}），为「{{brand}} · {{product_list}}」启动商业片筹备。
产品参数：
- 品类与物理档位：{{product_category}} / {{material_profile}}
- SKU 模式：{{sku_mode}}（single_dual_state 单品双态 | multi_sku 多品组合）
- 真品参考图：{{product_ref_images_or_none}}
- BGM 来源：{{bgm_file_or_style_brief}}

在花任何生图/生视频费用前，请先完成并交付这 4 项给我确认：
1. 建立《品牌视觉锁定卡》与《真实形态锚点卡》：优先提取真品参考图的外观/文字/包装点缀色（无实拍图再联网核实真实成分与官网视觉，严禁照搬参考片旧色调），制定非融底反差色盘与主光色温，并说明手部与台面视角政策（{{hand_policy}} / {{staging_camera_policy}}）。
2. BGM 拍点前置：若需选曲先输出 20 秒高潮试听小样；锁定 BGM 后探测 BPM 与强拍时间表，反推各幕精确秒数。
3. 用本次真实产品标题运行 scripts/make_font_sheet.py 生成 6–8 款本机字体对比样张卡，按品牌调性 {{typography_mood}} 推荐 2 款备选。
4. 列出全片文案、静帧/首帧规划表与核心动态提示词草案（含预算预估），经闸门 1A 文本盲审并等我确认后再生成静帧。

【Stage 1B 纠偏话术（静帧预览不对味时发送）】
第 {{scene_ids}} 幕的 {{issue_dimension}}（色盘 / 材质形态 / 字体气质 / 台面密度）偏离「{{brand}} · {{product_list}}」真实调性。请对照《品牌视觉锁定卡》与《真实形态锚点卡》修正为 {{target_direction}}，字体向 {{typography_mood}} 靠拢，先更新新版静态预览与深暗底抠图验收图给我确认，暂不进入视频生成。
```

---

## 模板 #3｜核心动态视频 5 块全参数化英文公式

```text
【5 块通用英文公式】
[{{camera_speed_and_lens}}, {{aspect_ratio}}. {{backdrop_color_and_light_ref}}, {{text_safe_zone}}.]
+ [{{subject_and_real_texture}}.]
+ [Single continuous unbroken motion within {{clip_duration_sec}}s: {{single_continuous_motion}}.]
+ [{{hand_interaction_policy}}. STRICTLY {{category_forbidden_objects}}, no text, no watermarks, no distortion.]
+ [Pure close-up dry realistic foley ONLY: {{foley_sound_desc}}. Strictly NO background music, NO piano, NO vocals, NO narration.]
```

参数填写规范：
- `{{camera_speed_and_lens}}`：按材质选速率——爆发水花/脆裂用 `1000fps macro slow-motion`；绵密泡沫/浓酱拉丝/3C 光影/织物用 `120fps–240fps smooth commercial macro`。
- `{{backdrop_color_and_light_ref}}`：**必须显式继承 Stage 1 锁定的色值与主光角度**（例：`Warm muted sage-grey matte backdrop (#A8C0BD) with soft 45-degree studio key light`），避免与前景静帧色差。
- `{{text_safe_zone}}`：按剪辑包排版与平台安全区填写（例：`clean uncluttered upper 24% below top safe margin for editorial typography`）。
- `{{clip_duration_sec}}`：严格匹配视频后端时长（MiniMax H3 填 `3`–`4`s 单一爆发动作；Veo 3.1 填 `8`s 单一连续动作）。
- `{{hand_interaction_policy}}` / `{{category_forbidden_objects}}`：直接从 `category-physics.md` 挂载，不混用品类词。

---

## 模板 #4｜Stage 4–6 12 帧验片、音轨鉴纯、数据驱动合片与双机检

```text
{{clip_count}} 段来自 {{video_backend}} 的原始视频已落盘至 {{raw_videos_dir}}，请完成验片、混音与终版合片（全程使用数据驱动代码合成，不用 AE）：

1. 【闸门 2 · 12 帧截窗救废片】对每段视频运行 scripts/trim_and_probe.py probe 生成 12 帧带时间戳拼图，并与前景真品静帧对照查穿帮；按节拍表 {{scene_window_map}} 挑出零变形黄金窗口精准截断（后半段崩坏直接裁掉），统一输出为 {{output_resolution}} @ {{output_fps}}fps、Rec.709 色彩空间。
2. 【音轨鉴纯与响度】检测各段原生音轨是否纯净（预期动作音：{{expected_foley_tags}}）；凡混入钢琴/杂音或静音的轨道立即剥离，按 {{fallback_sfx_policy}} 补配纯净独立 SFX。与已锁定的 BGM（{{bgm_path}}，{{bgm_bpm}} BPM）按鼓点混音，动作音瞬态处自动压低 BGM，成片统一标准化至 -14 LUFS（峰值 ≤ -1.0 dBTP）。
3. 【数据驱动合片 + 闸门 3A/3B】写入品牌中立的 project.json，通过 packs/{{pack_id}}/render_from_project.py 生成合成工程；先跑 scripts/lint_composition.py 做 0.5 秒自动机检，再跑 scripts/make_grid_9.py --transitions {{transition_timestamps}} 输出带 {{platform_safe_zone_preset}} 安全区框的 9 宫格与关键转场微检图给我终审，全项通过后再交付终版 MP4。
```

---

## 模板 #5｜一键调用 Skill & 扩充新剪辑包（`pack_02`...）

```text
【任意产品标准调用模板】
用 commercial-tvc Skill，为「{{brand}} · {{product_or_sku_list}}」（品类：{{product_category}}，SKU 模式：{{sku_mode}}，真品参考图：{{product_ref_images_or_none}}）制作一条 {{aspect_ratio}}、套用 {{pack_id}} 的商业片，输出目录：{{output_dir}}。先完成 Stage 1A 定调与预算预估再动工。

【扩充新剪辑包 · 第 1 步（只分析评估，不改 Skill）】
请按模板 #1 逐帧拆解新参考片 {{new_reference_video_path}}，并对照扩包准入门槛评估：① 静帧+代码占比是否 ≥ 50%；② 是否不依赖真人长连续表演；③ 关键转场能否用确定性代码复刻。先给评估结论，暂不修改 Skill。

【扩充新剪辑包 · 第 2 步（建包注册与回归自检）】
按 Skill 扩包规范，把刚才通过评估的风格建成 100% 品牌中立、数据驱动的 packs/{{new_pack_id}}/（含 template.html、project.schema.json、render_from_project.py）并注册到 packs/registry.json；用一份跨品类 mock project.json 跑通渲染生成与 scripts/lint_composition.py 回归自检后汇报结果。
```

---

## 附：外置跨品类视频词示范库（按材质档位按需参考，不写死在主模板）

- **稀液态（饮品/爽肤水，3s–8s，低风险 `x1`）**：
  `Commercial 1000fps macro slow-motion shot, 9:16 vertical. Warm muted sandstone matte backdrop with 45-degree side light, clean upper 24% for typography. A glossy pure ivory fresh milk wave surges smoothly upward from a continuous bottom liquid base under real gravity, crisp glossy droplets. STRICTLY NOT white-on-white, ZERO bottles, ZERO cups, ZERO hands, no text, no watermarks. Pure close-up dry foley ONLY: thick liquid wave surge and crisp droplets, strictly NO music, NO piano, NO voices.`
- **微米泡沫（美妆洁面，3s–4s I2V，低风险 `x1`）**：
  `Commercial 240fps macro slow-motion skincare texture shot, 9:16 vertical. Soft muted sage-grey matte backdrop (#A8C0BD) with diffused 45-degree studio light, clean upper 24% for typography. Dense snow-white micro-foam cloud wave surges gently upward from bottom-left to top-right with crisp translucent water droplets and fine silky pores. STRICTLY NOT white-on-white, ZERO hands, ZERO bottles, ZERO food or ice cubes, no text, no watermarks. Pure close-up dry foley ONLY: soft airy micro-foam fizz and delicate water droplets, strictly NO music, NO piano, NO voices.`
- **酥脆切面（固体烘焙/甜品，8s I2V，高风险 `x2–x3`）**：
  `Single unbroken 1000fps macro slow-motion food shot, 9:16 vertical. Deep crimson matte backdrop, clean upper 24% for text, bone-dry pale maple wood board. A whole glossy red candied apple on a wooden stick; clean food-grade gloved fingers grip ONLY the very top tip of the stick with a 6cm air gap. A stainless-steel knife makes ONE clean off-center vertical slice, shattering the glassy sugar shell to reveal pure white seedless flesh. ZERO bare skin, ZERO nails, ZERO seeds, no text. Pure close-up dry foley ONLY: loud glassy sugar crack and crisp slice, strictly NO music, NO piano, NO voices.`
- **硬质工业品（3C 数码/耳机，3s–4s I2V，中风险 `x1–x2`）**：
  `Commercial 180fps studio product macro shot, 9:16 vertical. Cool brushed titanium-grey matte backdrop (#3A4046) with crisp 45-degree rim light, clean upper 24% for typography. Precision matte anodized aluminum wireless earbud charging case snaps smoothly shut in one single controlled motion as a subtle cool specular highlight glides across the chamfered metal edge. ZERO hands, ZERO liquid splash, ZERO distorted logos, no text, no watermarks. Pure close-up dry foley ONLY: crisp magnetic metallic click and subtle precision hinge snap, strictly NO music, NO piano, NO voices.`

---

## 模板 #6｜Seed Audio 1.5 双轨商业音频提示词（柔和 BGM + 可选干声人声口播）

### 6A. 柔和克制商业垫乐 BGM（`dola-seed-audio-1.5`，约 ¥0.44）
```text
一段约 {{bgm_duration_sec}} 秒的高端 {{brand_mood}} 商业广告纯器乐背景垫乐（完全无人声、无旁白、无歌词）。
整体听感 {{acoustic_vibe}}（例：清透、温柔、呼吸感强、高级克制、绝不吵闹）。
乐器编配：{{instruments}}（例：弱音毛毡钢琴弹奏舒缓分解和弦，辅以水滴感玻璃马林巴点缀与温暖空气感氛围垫音，轻柔律动约 {{target_bpm}} BPM），为前景人声旁白留出充裕中频空间。
严禁刺耳电音、严禁轰头舞曲鼓点、严禁人声与杂音；在 {{fade_out_sec}} 秒左右自然柔和收尾。
```

### 6B. 纯干声分句商业口播（`dola-seed-audio-1.5`，约 ¥0.31，配合 `scripts/mix_voice_bgm.py` 毫秒卡幕）
```text
专业录音棚纯干声商业广告旁白（完全无混响杂音、绝对不要任何背景音乐、不要钢琴、不要音效、不要环境底噪）。
说话人：{{voice_persona}}（例：25岁左右温柔清透、带轻微高级气声与松弛感的护肤品女声，吐字清晰克制、绝不喊麦不生硬）。
请清晰朗读以下 {{line_count}} 句短广告词，每句之间保持约 1.5 秒完全安静的停顿，方便后期分句卡幕剪辑：
{{voiceover_lines}}
再次强调：100% 纯干声人声，每句之间清晰停顿，严禁任何背景音乐或乐器。
```
