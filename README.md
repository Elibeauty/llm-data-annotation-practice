# llm-data-annotation-practice · 大模型数据标注与评测练习

标注人：Eli Wu

面向大模型数据标注 / 评测岗位的练习作品集。目前包含两份完整作品：图片矩形框标注（两张图，难度递进）。

## 作品一：图片矩形框标注（practice-street-01）

| 项目 | 内容 |
|---|---|
| 素材 | `assets/practice-street-01.jpg`（AI 生成，提示词见 `assets/image-request-01.json`） |
| 工具 | Labelme 7.11.1 |
| 标注时规范 | `guideline/bbox-v0.md` |
| 标注结果 | `annotations/practice-street-01.json`（26 个框） |
| 犹豫记录 | `annotations/notes.md`（9 条已标注但犹豫、4 条决定不标、6 条规范缺口） |
| 复查报告 | `review/round1-review.md` |

### 验收结果

- 26 个框，11 个类别全部在类别表内
- description 覆盖率 100%，格式统一为 `obj_id | 依据 | 置信度`
- 置信度分布：high 17 / mid 8 / low 1
- 坐标合法、无越界、无低于 2% 门槛的框、无重复框
- 犹豫记录 13 条，满足不少于 3 条的验收要求

### 过程中发现并改掉的问题

1. 7 处框的位置或类别错误：货车框画到画面边缘、把右侧深色车包进去；深色车只框了上半截；右上角树框下边多画约 9% 图高；灌木与花盆误标为 tree / trash_bin。
2. 把置信度拼进类别名（`other 置信度 low`），属于非法类别；改为 label 只放类别、置信度写进 description。
3. 依据全空、obj_id 缺失：统一为 description 三段式格式。
4. 编辑形状未结束时保存按钮为灰、改动不落盘：按 Esc 或点空白处结束编辑后再保存。

## 作品二：图片矩形框标注（practice-street-02，更难的街景）

| 项目 | 内容 |
|---|---|
| 素材 | `assets/practice-street-02.jpg`（AI 生成，遮挡更多、含远处小目标与招牌文字；提示词见 `assets/image-request-02.json`） |
| 工具 | Labelme 7.11.1 |
| 规范 | `guideline/bbox-v1.md` + 任务卡 `guideline/task-street-02.md` |
| 标注结果 | `annotations/practice-street-02.json`（41 个框） |
| 犹豫记录 | `annotations/notes-street-02.md`（7 条已标注但犹豫、3 条决定不标、1 条规范缺口） |

### 验收结果

- 41 个框，15 类封闭集全部合法，other 2 个（上限 3）
- description 覆盖率 100%，三段式，obj_id 与 shapes 数组序号一致
- 置信度分布：high 30 / mid 10 / low 1
- 无低于 2% 门槛的框（最矮归一化高 25），坐标合法、无越界
- 首次使用 v1 新增类别：shrub、awning、sign_post、air_conditioner

### 跨图一致性（对照作品一）

- mid 数量接近（第一张 8 个，第二张 10 个）
- 2% 门槛两张图都无违规
- 人物都只框整体，未拆分

### 过程中发现并改掉的问题

1. 3 个只露头发/帽子的人头低于 2% 门槛，已删除并记入「决定不标的」
2. description 分隔符混用全角 `｜` 与半角 `|`，已统一为半角
3. 删除框后 obj_id 整体错位 3（9–41 号框），已重新对齐
4. 遮挡类框置信度原为 high（7 个），已降到 mid
5. 两组高重叠框（obj_4/obj_5、obj_11/obj_12）经确认不是重复，已在 notes 说明，置信度降到 mid

## 作品三：图片矩形框标注（practice-street-03，刻意做简单的街景）

| 项目 | 内容 |
|---|---|
| 素材 | `assets/practice-street-03.jpg`（AI 生成，提示词见 `assets/image-request-03.json`） |
| 工具 | Labelme 7.11.1 |
| 规范 | `guideline/bbox-v2.md` + 任务卡 `guideline/task-street-03.md` |
| 标注结果 | `annotations/practice-street-03.json`（13 个框） |
| 犹豫记录 | `annotations/notes-street-03.md`（3 条已标注但犹豫、2 条决定不标、3 条规范缺口） |

### 验收结果

- 13 个框，11 类全部合法，other 0 个
- description 覆盖率 100%，三段式，obj_id 与 shapes 数组序号一致
- 置信度分布：high 10 / mid 3（77/23），与作品二（73/24/2）接近
- 无低于 2% 门槛的框，坐标合法、无越界
- v2 第 6 节判据首次实战验证：两组跨类别高重叠按判据一判断并记录

### 过程中发现并改掉的问题

1. obj_id 错位 1 处（#8 tree 写成 obj_7）→ 已对齐
2. **为了控制框数故意不标 3 个物体**（sign_post / awning / signboard）→ 补标，框数 10 → 13；任务卡措辞同步修正为「框数是工作量参考，不是上限，标全优先」
3. notes 补上三条规范缺口：跨类别高重叠、跨类别高重叠的限定条件、结构性包含排除；这三条已在 bbox-v3 落地

## 作品四：音频标注与评测（audio-eval）

| 项目 | 内容 |
|---|---|
| 练习一 | 音频综合测评 15 条（语音 / 音乐 / 环境声），8 维度 + 情绪 / 风格 |
| 项目 | AV-EVAL-2026-01 模拟商业项目：任务 A 主观评测 20 条 + 任务 B 事件标注 8 个场景 |
| 成绩 | 语音音质 vs 真人 MOS r = 0.95；事件召回率 62% → 100%；边界误差 0.17 秒 |
| 规范 | A v1.0 → v1.1 → v1.2 → B v1.1 → **audio-v1**（合并 A/B，新增 6 条条款） |
| 详见 | `audio-eval/README.md` |

## 作品五：语音转写（asr-transcription）

| 项目 | 内容 |
|---|---|
| 素材 | 14 条中文朗读语音（4–9 秒），含 2 条劣化版 |
| 任务 | 按转写规范做忠实转写 |
| 成绩 | 字错误率 **3.71% → 0.86%**；完全正确条目 5 → 11 条；漏字 0 |
| 规范 | transcription v1 → v1.1（括号规则细化、非语音事件、标记格式、通读检查语义） |
| 详见 | `asr-transcription/README.md` |
## 作品六：说话人日志（speaker-diarization）

| 项目 | 内容 |
|---|---|
| 素材 | 8 条对话（2–3 人），含重叠、同一人连续两段、背景音乐/噪声 |
| 任务 | 标出每个说话人的片段，同一人用同一编号 |
| 成绩 | 召回/精确 **100%**、边界 **0.20 秒**、ID 一致性 **86% → 100%** |
| 规范 | speaker v1.0 → v1.1（新增「怎么判断是不是同一个人」） |
| 详见 | `speaker-diarization/README.md` |
## 作品七：音频信号测量与体检（signal-measurement）

| 项目 | 内容 |
|---|---|
| 素材 | 10 条：语音 6、音乐 2、环境声 2（含 3 条自行劣化 + 2 条项目劣化） |
| 任务 | 用 ffmpeg / ffprobe 测量客观指标，逐条给出可用性诊断 |
| 指标 | 采样率 / 位深 / 声道 / 时长、峰值、RMS、Flat factor、I (LUFS)、LRA、True Peak、低频与高频带占比 |
| 产出 | 指标表 + 逐条诊断 + 4 条横向结论 + 可复用体检脚本 |
| 详见 | `signal-measurement/README.md` |

## 规范演进

- `guideline/bbox-v0.md`：阶段一首版，用于第一张图。
- `guideline/bbox-v1.md`：第二张图起启用。坐标改为像素、新增 shrub / awning / sign_post / air_conditioner、明确假人与海报不算 person、明确 other 使用规则、强制 description 三段式、新增跨图一致性检查。
- `guideline/task-street-02.md`：第二张图任务卡，含 15 类封闭集、三条判据、易混速查、自检与一致性自查。
- `guideline/bbox-v2.md`：第三张图起启用。新增「同类框高重叠：重复还是前后遮挡」判据（四条判据 + 三种处理 + 两个已验证示例）；自检清单、验收标准与跨图一致性各增加相应条目。
- `guideline/task-street-03.md`：第三张图任务卡，含「标全优先于控制框数」规则与一致性自查。
- `guideline/bbox-v3.md`：第四张图起启用。第 6 节触发范围从同类别扩到任意类别，新增「跨类别交织」触发条件与「大框包住小框」「结构性包含」两种不触发情况；示例表扩到六组；自检与验收改为「触发第 6 节的框对」，并加入「标全优先于控制框数」。
- `guideline/v0.md`：视频人工评测规范（后续练习用）。
- `guideline/image-v0.md`：图片标注完整版规范，含文字标注与质量评分（本阶段未启用）。

## 目录结构

```
guideline/     标注规范（v0 / v1）与任务卡
annotations/   标注结果与犹豫记录
review/       复查报告
assets/       练习图与生成提示词
docs/         自学入口手册
audio-eval/   音频标注与评测项目（规范、质检与复检报告）
asr-transcription/  语音转写练习（规范、质检与复检报告）
speaker-diarization/  说话人日志标注（规范、质检与复检报告）
signal-measurement/  音频信号测量与体检（指标表、诊断、体检脚本）
```

## 说明

- 练习素材为 AI 生成，不是真实照片；练习图与生成提示词都在 `assets/` 目录。
- `docs/handbook.md` 是自学入口手册：工具、评测框架、数据集、练习计划。
