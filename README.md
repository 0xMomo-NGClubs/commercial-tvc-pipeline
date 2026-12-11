# Commercial TVC Pipeline（通用商业广告片生产线 v2）

将商业广告片（支持 `9:16` 竖屏 / `16:9` 横屏、任意品类、单 SKU 双态与多 SKU 组合、支持纯节奏版与人声口播版）沉淀为**三层解耦的通用 Skill、可插拔数据驱动剪辑包与全自动质检混音工具链**。

## 一站式模型接入（ZZAI）

本流程所需的**静帧生图、核心动态视频、柔和商业 BGM 与干声人声口播**均可在一个 **ZZAI** 账号内统一完成（如尚未开通，可前往 [ZZAI 官网](https://www.zzai.app/?s=xhFC) 注册并配置 MCP/Agent 接入；也兼容本地生图或 Google Flow 赠送积分方案）：

- **静帧 / 首帧生图**：默认 **GPT 2.6 低价版**（`zhenzhen-image-g-v2.6-lowprice`，实测 **`1K` 为最甜点**，约 `¥0.04/张`）
- **核心动态视频（按需自由选型）**：样片实测主力 **MiniMax H3 ComfyUI Max**（`minimax-h3-comfyui-max`，`1280p` 3s 约 `¥0.12/条`），亦可按预算与风格在 ZZAI 内自由切换 **Seedance 2.0 / 2.5**、**HappyWan（含 Prime）**、**MAGI-2**、**Veo 3.1 Fast**、**Kling 4.0** 等主流视频模型
- **商业音频（BGM + 可选人声口播）**：字节 **Seed Audio 1.5**（`dola-seed-audio-1.5` 生成柔和克制 BGM 约 `¥0.44` + 可选多句纯干声商业口播约 `¥0.31`，配合 `scripts/mix_voice_bgm.py` 自动毫秒卡幕 + Sidechain Ducking 闪避混音）

## v2 核心架构（三层解耦）

1. **共享元规则底座（全品类不变）**：视觉锚点优先、非融底反差色盘、受控外观走 I2V、光源色温跨镜继承、预算硬闸门、视频音轨防重叠（MiniMax H3 必 `--mute-audio`）、独立视角三道闸门与「每关最多返修 1 轮」止损出口。
2. **品类材质包（按产品动态挂载）**：`skill/commercial-tvc/references/category-physics.md` 覆盖 10 档跨品类材质，隔离手部/台面政策，并为护肤/个护/穿戴品类内置 **1–2 段同人物真人感官使用镜**规范。
3. **可插拔数据驱动剪辑包（`packs/pack_01/` 等）**：100% 品牌中立、由纯数据 `project.json` 驱动（内置 macOS 中文字体 PostScript `@font-face` 映射、7 帧擦除、6 帧杂志滑出、5 帧电梯换态、4 帧模糊甩屏），支持随时两步扩充 `pack_02`、`pack_03`。

## 目录结构

```text
commercial-tvc-pipeline/
├── README.md
├── skill/commercial-tvc/             # 通用商业片 Agent Skill v2（可直接安装到 Agent skills 目录）
│   ├── SKILL.md                      # 共享底座 + ZZAI 引导 + 7 阶段 SOP + 扩包规范
│   └── references/
│       ├── zzai-model-matrix.md      # ZZAI 注册引导 + GPT 2.6 1K / MiniMax / Seedance / HappyWan / MAGI-2 / Seed Audio 1.5 矩阵
│       ├── category-physics.md       # 10 档跨品类物理材质 + 护肤真人感官镜 + 坑位映射
│       ├── prompt-templates.md       # 6 段全参数化提示词模板（含 Seed Audio 1.5 BGM/口播词）
│       └── three-gates-checklist.md  # 三道硬闸门 + 音轨实听防重叠 + 返修超限出口
├── packs/
│   ├── registry.json                 # 剪辑包注册表与扩包准入门槛
│   └── pack_01/                      # 八幕快剪数据驱动模板（100% 品牌中立）
│       ├── project.schema.json
│       └── render_from_project.py
├── scripts/                          # 零外置依赖全套质检与混音脚本（stock Python + ffmpeg + Chrome）
│   ├── make_font_sheet.py            # 闸门 1A：真实产品标题 8 款本机商业字体对比样张卡
│   ├── check_cutout_dark.py          # 闸门 1B：深暗底（炭黑/酒红）抠图白边与防抠穿验收图
│   ├── trim_and_probe.py             # 闸门 2：12 帧带时间戳截窗拼图 + 音轨鉴纯/静音 + Rec.709 裁切
│   ├── lint_composition.py           # 闸门 3A：0.5s 自动代码机检（路径隔离/占位符/WCAG对比度）
│   ├── analyze_bgm.py                # 20s 试听切样 + BPM 拍点规划 + -14 LUFS 标准化
│   ├── mix_voice_bgm.py              # Seed Audio 1.5 双轨干声分句检测 + Sidechain Ducking 混音无损压片
│   └── make_grid_9.py                # 闸门 3B：9 宫格安全区终审 + 关键转场前后 5 帧微检条带
└── projects/
    └── guanggao-ximiannai/           # 护肤洁面跨品类实测样片（v1 → v2 真人感官 + v2.1 Seed Audio 1.5 双轨）
```

## 快速上手（任意新产品）

1. **Stage 0–1（零花销定调）**：放产品真品图进 `projects/<slug>/input/` → 确认视频模型（MiniMax H3 / Seedance 2.0-2.5 / HappyWan / MAGI-2 / Veo 3.1 等）与是否开启真人感官镜、人声口播 → 跑 `scripts/make_font_sheet.py` 挑定本机商业字体 → 过闸门 1A。
2. **Stage 2（`1K` 锁静帧与首帧）**：用 GPT 2.6 低价版 **`1K`** 出静帧与真人/产品首帧 → 若需透明抠图必跑 `scripts/check_cutout_dark.py` → 过闸门 1B。
3. **Stage 3–4（拍动态与 12 帧截窗）**：按所选模型拍核心动态 → `scripts/trim_and_probe.py` 抽 12 帧截窗（MiniMax H3 必 `--mute-audio` 防重音乐）→ 过闸门 2。
4. **Stage 5–6（数据驱动合成 + Seed Audio 1.5 双轨终混）**：写 `project.json` → `packs/pack_01/render_from_project.py` → `lint_composition.py` + `hyperframes render` → `dola-seed-audio-1.5` 出柔和 BGM 与可选干声口播 → `scripts/mix_voice_bgm.py` 自动闪避混音与 `-14 LUFS` 标准化 → `scripts/make_grid_9.py --transitions ...` 终审交付。

## 参考与致谢

- 方法论最初受 [@369Serena](https://x.com/369Serena/status/2129845197198827522) 分享的「AI + 代码合成商业片」实操思路启发，在此基础上重构为品牌中立、跨品类通用、支持多视频模型与 Seed Audio 1.5 双轨混音的开源工作流。

## License

MIT License — 详见 [LICENSE](LICENSE)。
