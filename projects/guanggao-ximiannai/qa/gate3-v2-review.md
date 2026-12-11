# 闸门 3｜9 宫格与转场终审报告（广告洗面奶 v2）

- **终版成片**：`output/guanggao-ximiannai_v2_1080x1920_50fps.mp4`（大体积终片按 `.gitignore` 规则不入库，可在本地用 `hyperframes render` 复现）
- **规格核验**：`1080×1920`、`50fps`、`22.10s`、`26.0 MB`、H.264 + AAC 48kHz 立体声
- **响度核验**：`Integrated -14.2 LUFS`、`True Peak -1.2 dBTP`（无削波、单轨纯净 126 BPM 商业 BGM，**0 双音乐重叠**）
- **v2 增量实际花费**：**¥0.32**（2 张 GPT 2.6 低价版 `1K` 真人首帧 ¥0.08 + 2 条 MiniMax H3 `1280p` 3s 真人视频 ¥0.24）
- **质检附件**：`qa/gate3_v2_grid_9.png`、`qa/gate3_v2_grid_9_transitions.png`

## 本次实测新增关键工程发现（已沉淀入 Skill v2 仓库）

1. **MiniMax H3 音轨强制静音铁律**：实听验证即使在中英双语提示词里写死 `Strictly ZERO background music / 绝对不要背景音乐`，`minimax-h3-comfyui-max` 仍会强制生成自带配乐（电钢/Lo-fi 旋律）。因此凡使用 MiniMax H3 出片，闸门 2 必须默认 `--mute-audio` 剥离视频自带音轨，绝不与主 BGM 重叠。
2. **GPT 2.6 低价版 `1K` 为最甜点**：`1K` 生成的两张同人一致性真人护肤首帧（`VF4_human_foam.png` / `VF5_human_rinse.png`）质感与肤质细节均达 4A 棚拍级，单张仅 ¥0.04。
3. **macOS `@font-face` PostScript 映射**：在 HyperFrames Headless Chrome 中使用本机 `Songti SC` 须写 PostScript 名 `local('STSongti-SC-Bold')` / `local('STSongti-SC-Regular')`，避免被无衬线字体静默回退。
4. **护肤品类真人感官镜**：S4（泡沫上脸打圈）+ S5（捧水冲净水光肌）以同人物同底色承接，商业代入感与转化氛围较纯静物版大幅提升。

## 逐项终审结论

- [x] **01 Songti SC 真衬线生效**：S2–S5 极简卡点字幕、S6 右侧竖线态标、S8 定版主标题均正确呈现典雅宋体。
- [x] **安全区与零遮挡**：S4/S5 顶部文字稳坐发带上方纯背景区；S8 主标留足呼吸感，底部卖点落在石材台面下方零压翻盖。
- [x] **4 处精准转场通过微检**：7 帧线性擦除（1.90s）、6 帧杂志滑出（3.80s）、无割裂白线 5 帧电梯换态（11.40s）、4 帧纵向动态模糊甩屏（17.50s）均清晰流畅，无黑帧/闪帧。
- [x] **音频纯净无重叠**：全片 5 段视频全部剥离 H3 自带音乐，126 BPM 主 BGM 踩准 1.90s 小节切点，终片 `-14.2 LUFS` 达标。
