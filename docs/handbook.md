# 音视频评测与标注 · 自学入口手册

> 链接核实时间：2026-12-24。抓取受限的页面已用其他来源交叉确认，状态见文末「核实状态」。

## 0. 今天就开始（60 分钟）

1. 装一个标注工具（二选一）
   ```bash
   pip install potato-annotation      # 轻量，YAML 配置，自带波形/逐帧
   pip install -U label-studio        # 功能全，模板多，适合多人协作
   ```
2. 准备 10 段素材：自己录 5 段语音（故意带底噪、远场、口音）+ 手机拍 5 段短视频。真实素材比干净数据集更练判断。
3. 写 v0 规范：3 个维度，每维 0–2 分，每级一句**可观察**描述 + 1 个正反例。
4. 标 10 条，每条写一句判定依据。
5. 记录：哪几条你自己都犹豫？那就是规范缺口，写下来。

这一步做完，你就已经有了第一份「规范 + 标注 + 依据」的材料。

## 1. 学习入口（按顺序）

### 1.1 方法论（先读，2–3 天）
- InstructGPT 附录的标注说明（公开 guideline 范本）：https://arxiv.org/abs/2203.02155
- LLM-as-Judge / MT-Bench（位置偏差、长度偏差、自我偏好）：https://arxiv.org/abs/2403.04132
- Krippendorff's alpha 与 Cohen's κ：要点是「比随机一致高出多少」；评分型标注要按 ordinal / interval 算，用 nominal 会严重低估一致性。
- 岗位 JD 反推的维度清单（面试和写规范都直接用）：
  - 视频：清晰度、完整性、内容一致性、镜头质量、时序合理性、画面美学、动态质量
  - 音频：音质、噪声、可懂度、音画同步、说话人、情绪
  - Caption：准确性、完整性、相关性、时序对齐、事实正确性、语言质量；错误类型 = 幻觉 / 遗漏 / 主体错误 / 动作错误 / 时序错位 / 冗余
  - 方法词：GSB（Good/Same/Bad）、ABS（绝对打分）、指令遵循

### 1.2 基准论文（读方法，不刷榜）
- Video-MME（视频理解，看时长分层与 QA 设计）：https://arxiv.org/abs/2405.21075 ，官网 https://video-mme.github.io/
- MMAU-Pro（音频，49 项能力、专家标注、含长音频与空间音频）：https://arxiv.org/abs/2508.13992
- AudioBench（音频大模型通用基准）：https://github.com/pengyizhou/AudioBench

### 1.3 工程基础
- ffmpeg / ffprobe：抽帧、切片、读码率与时长（`ffprobe -show_streams`）
- 响度与削波：ffmpeg `loudnorm` / `ebur128` 滤镜
- Python：`pandas` 处理标注表，`krippendorff` 算一致性

## 2. 开源项目清单

### 2.1 标注工具
| 项目 | 用途 | 入口 | 状态 |
|---|---|---|---|
| Label Studio | 图像/音频/视频/文本统一平台，模板多，可接模型预标注 | https://github.com/HumanSignal/label-studio | Apache-2.0，28.9k star，仍在维护 |
| CVAT | 视频/音频专业标注，自带质检：Ground Truth/Honeypot、标注一致性比较 | https://github.com/cvat-ai/cvat | MIT，17.3k star，2018 年起持续维护 |
| Potato | YAML 配置；音频波形 + ELAN 式分层标注、视频逐帧；本地跑 Whisper 与说话人分离做预标注 | https://github.com/davidjurgens/potato | `pip install potato-annotation`，有在线 demo |
| ELAN | 桌面端多层时间对齐标注，EAF 格式，语言学/手势/多模态语料常用 | https://www.mpi.nl/tools/elan/ （7.1 版安装包如 ELAN_7-1_win.msi） | 源码 GPL3；官网页面对自动抓取返回 403 |
| Praat | 声学分析：基频、频谱、共振峰 | https://www.fon.hum.uva.nl/praat/ | 长期稳定 |

CVAT 的质检功能最值得专门看一遍——它把「抽检、金标准、一致性」做成了产品形态，正好对应岗位 JD 里的质检职责。

### 2.2 评测框架
- VLMEvalKit（OpenCompass）：一条命令在多个基准上评测模型，统一数据准备、推理、答案解析与指标；已支持 Video-MME-v2、Video-MMLU 等视频基准与 MMSU 音频评测。https://github.com/open-compass/VLMEvalKit （Apache-2.0，仍在维护）
  - 注意：它自己声明不保证复现所有论文原始分数（提示模板与评测范式可能不同），别把它的数字当权威。

### 2.3 音频质量 / MOS 预测
| 项目 | 用途 | 入口 | 状态 |
|---|---|---|---|
| NISQA | 无参考预测 MOS + 四维度（Noisiness / Coloration / Discontinuity / Loudness），也有 TTS 自然度权重 | https://github.com/gabrielmittag/NISQA | PyTorch，含预训练权重 |
| UTMOS22 | 自监督特征预测 MOS，VoiceMOS 2022 方案 | https://github.com/sarulab-speech/UTMOS22 | MIT；README 自述代码测试不充分，属比赛发布版 |
| NISQA Corpus | 14,000+ 条语音（模拟 + 真实通话/会议条件），每条带总体 MOS 与四维度人评，共 97,000+ 条评分 | https://zenodo.org/records/4728080 | 15.9 GB 单 zip；部分子集仅限非商用研究 |

**NISQA Corpus 是练「和人标对齐」的最佳素材**：它自带真人评分，你可以先自己标 50 条，再和官方人评比一致性——这正是面试里「你的尺度和别人一致吗」的实证。

### 2.4 语音处理（做预标注）
- pyannote.audio：说话人分离（who spoke when），开源模型在 HF 上（如 `pyannote/speaker-diarization-community-1`），需 HF token。https://github.com/pyannote
- Whisper / faster-whisper：预转写，标注时只做校对而不是从零打字。

### 2.5 一致性计算
- `pip install krippendorff`（Fast Krippendorff，PyPI 上有）：https://pypi.org/project/krippendorff/
  - 注意：内部用 V×V 矩阵，标签取值种类 V 必须较小，种类多时内存吃紧。
- `statsmodels.stats.inter_rater.cohen_kappa_score`：两人分类标注用。

### 2.6 数据集
| 数据集 | 内容 | 入口 | 许可/体积 |
|---|---|---|---|
| LLaVA-Video-178K | 178,510 条 caption + 96 万开放 QA + 19.6 万选择题，按视频时长分 config | https://huggingface.co/datasets/lmms-lab/LLaVA-Video-178K | Apache-2.0，仅限学术/教育 |
| Video-MME | 900 段视频、254 小时、2,700 条专家标注 QA | https://video-mme.github.io/ | 视频体积大，先取短时长子集 |
| MMAU-Pro | 5,305 条专家标注音频 QA，49 项能力，含长音频/多音频/空间音频 | https://github.com/sonalkum/MMAUPro （HF: gamma-lab-umd/MMAU-Pro） | 论文报告人类约 78%，可对照 |
| Emilia / Emilia-YODAS | 真实场景语音，六语种；YODAS 部分 CC BY 4.0 | https://www.modelscope.cn/datasets/AI-ModelScope/Emilia-Dataset | 总量 TB 级，务必用 streaming 取子集 |
| WenetSpeech | 中文 10,000+ 小时，分领域（会议、访谈、综艺等） | https://github.com/wenet-e2e/WenetSpeech | Apache-2.0，需申请下载密码；太重，先别下 |

## 3. 七天训练计划（每天 1–2 小时）

- **Day 1**：装工具 + 标 10 条 + 写 v0 规范（见第 0 节）。
- **Day 2**：读 InstructGPT 附录 + LLM-as-Judge 论文，把你的 v0 规范改成 v1（补边界情况）。
- **Day 3**：音频日。装 NISQA，跑 20 条预测；自己盲听标 20 条 MOS；算两者相关。
- **Day 4**：视频日。用 ffmpeg 抽帧（每秒 1 帧）+ ffprobe 读参数；写视频画质与镜头质量的 v1 rubric。
- **Day 5**：双人一致性。找一个朋友各标 20 条，算 κ/α；把分歧逐条写进规范 v2。
- **Day 6**：错误类型学。给 30 条模型 caption 打错误标签（幻觉/遗漏/主体/动作/时序/冗余），出错误分布图。
- **Day 7**：出报告：规范版本、κ、错误分布、3 条改进建议。放进一个 GitHub 仓库，这就是你的作品集。

## 4. 三个练习（带验收标准）

**练习 A · 音频 MOS 校准**
取 NISQA Corpus 子集 50 条，盲听标 MOS（1–5）+ 四维度；与官方人评算 Pearson/Spearman 与一致性。验收：能说清你在哪个维度偏离最大、为什么（尺度漂移？耳机差异？）。

**练习 B · 视频 Caption 错误类型学**
30 段视频 × 2 个模型生成的 caption，六类错误标签 + GSB 成对比较。验收：双人 κ > 0.6；输出错误类型分布图。

**练习 C · 自动化与人评对照**
NISQA/UTMOS 预测值 vs 你的人评；ffprobe 客观参数（码率、分辨率、帧率）vs 你的画质评分。验收：给出「哪些维度机器能替代、哪些不能」的结论——这是面试里最值钱的一句话。

## 5. 常见坑

- 别一上来跑大基准：要 GPU、要时间，而且分数对你求职没意义。
- 数据集先取子集：Video-MME、Emilia、WenetSpeech 都是几十 GB 到 TB 级。
- 许可看清：LLaVA-Video-178K 仅学术；NISQA Corpus 部分子集仅非商用。
- 标之前先写规范，否则一致性数字没有解释力。
- 评分型标注用 ordinal/interval 算 alpha，不要用 nominal。
- 模型预标注只能当草稿：ASR 会漏、分离会错，这恰好是你要标出来的「模型错误」。

## 6. 核实状态

- **直接打开核实**：VLMEvalKit、Label Studio、CVAT、UTMOS22、NISQA、krippendorff（PyPI）、Video-MME 官网、NISQA Corpus（Zenodo）。
- **搜索结果交叉确认**：AudioBench、MMAU-Pro、Potato、LLaVA-Video-178K、Emilia、WenetSpeech、pyannote、ELAN（官网页面对抓取返回 403，安装包地址来自 winget 列表）。
- **未核实，谨慎引用**：Praat 官网地址（https://www.fon.hum.uva.nl/praat/）未在本次核实，请从 https://praat.org 进入；PhysCapBench（视频 caption 物理幻觉基准，1500 条人工核验视频）仅见于聚合站点，仓库与论文请自行确认后再用。
