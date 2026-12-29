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

## 规范演进

- `guideline/bbox-v0.md`：阶段一首版，用于第一张图。
- `guideline/bbox-v1.md`：第二张图起启用。坐标改为像素、新增 shrub / awning / sign_post / air_conditioner、明确假人与海报不算 person、明确 other 使用规则、强制 description 三段式、新增跨图一致性检查。
- `guideline/task-street-02.md`：第二张图任务卡，含 15 类封闭集、三条判据、易混速查、自检与一致性自查。
- `guideline/bbox-v2.md`：第三张图起启用。新增「同类框高重叠：重复还是前后遮挡」判据（四条判据 + 三种处理 + 两个已验证示例）；自检清单、验收标准与跨图一致性各增加相应条目。
- `guideline/v0.md`：视频人工评测规范（后续练习用）。
- `guideline/image-v0.md`：图片标注完整版规范，含文字标注与质量评分（本阶段未启用）。

## 目录结构

```
guideline/     标注规范（v0 / v1）与任务卡
annotations/   标注结果与犹豫记录
review/       复查报告
assets/       练习图与生成提示词
docs/         自学入口手册
```

## 说明

- 练习素材为 AI 生成，不是真实照片；两张练习图在 `assets/` 目录，生成提示词同目录。
- `docs/handbook.md` 是自学入口手册：工具、评测框架、数据集、练习计划。
