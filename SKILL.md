---
name: tcm-proofreading
description: Use this skill when the user asks about 中医讲稿校对 or 张驰老师课程整理 or 伤寒论/黄帝内经/伤寒明理论/神农本草经 自动校对. A source-grounded transcript cleanup tool that uses DeepSeek V4 Pro API to auto-correct voice-recognition errors in TCM lecture transcripts (伤寒论, 黄帝内经, 伤寒明理论, 神农本草经) and embed 经典原文 citations in standardized format. Supports per-course specialized prompts (【XX条】 for 伤寒论, 【原文：...】 for 黄帝内经, **"xxx"** for 伤寒明理论, 【《本经》原文】 for 神农本草经) with intelligent config loading, dry-run mode, and macOS SSL compatibility.
tags: [中医, 伤寒论, 黄帝内经, 伤寒明理论, 校对, DeepSeek, 张驰]
---

# 中医讲稿校对工具(支持四门课程)

基于 DeepSeek V4 Pro API,对张驰老师系列中医课程(伤寒论、黄帝内经、伤寒明理论、神农本草经)的语音转写稿进行智能校对,自动修复语音识别错误并补全经典原文。

## 支持的课程

| 课程 | Prompt 文件 | 引用格式 | 章节特点 |
|---|---|---|---|
| **伤寒论** | `references/prompt_shanghanlun.txt` | 【XX条】... | 按条文编号(第65条) |
| **黄帝内经·素问** | `references/prompt_neijing.txt` | 【原文：...】 | 按篇章主题,修复古文同音字 |
| **伤寒明理论** | `references/prompt_minglilun.txt` | **"xxx"**(加粗) | 按歌诀格式,成无己《伤寒明理论》专题 |
| **神农本草经** | `references/prompt_shennong.txt` | 【《本经》原文】 | 按药物分类,补全《本经》原文 + 跨经典引用 + 人名书名校正 |

## 核心能力

### 通用能力

- ✅ 使用 DeepSeek V4 Pro 模型(1M 上下文,最大 384K 输出)
- ✅ 通过 curl 调用 API(规避 macOS Python requests 的 SSL 证书问题)
- ✅ 智能配置加载(config.json → config_template.json fallback + 占位符检测)
- ✅ dry-run 预览模式(不实际调用 API)
- ✅ 范围批处理(`--start N --end M`)
- ✅ 单文件处理(`--single <文件名>`)

### 各课程特色

- **伤寒论**:补全《伤寒论》具体条文编号(第65条、第28条等)
- **黄帝内经**:修复古文语音识别错误(徇齐→伺齐、敦敏→敦每、耍而散→奥而散、当消渴→当消环)
- **伤寒明理论**:保留歌诀三首歌诀格式,加粗经典原文引用

## 准备工作

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

(requirements.txt 只有一行: `requests` — 但本工具**实际使用 curl**,所以 requirements.txt 是可选的)

### 2. 创建配置文件

```bash
cp config_template.json config.json
# 编辑 config.json,填入 DeepSeek API key 和你的目录路径
```

**config.json 示例:**
```json
{
  "api_host": "https://api.deepseek.com",
  "api_key": "sk-xxxxxxxxxxxxxxxxxxxxx",
  "model": "deepseek-v4-pro",
  "input_dir": "/你的讲稿目录",
  "output_dir": "/你的输出目录",
  "max_tokens": 384000
}
```

> **智能 fallback**: 如果 config.json 缺失,工具会自动读取 config_template.json。如果 api_key 包含占位符(如 `YOUR_DEEPSEEK_API_KEY_HERE`),工具会给出明确提示。

### 3. 验证配置(可选)

```bash
python3 scripts/tcm_proofreader.py --list
```

确认输入目录中能识别到正确的 .txt 文件。

## 使用方法

### 处理单个文件

```bash
python3 scripts/tcm_proofreader.py --course neijing --single "37.《黄帝内经·素问》脉要精微论丙.txt"
```

### 批量处理(范围指定)

```bash
# 处理 伤寒论 第 1-30 讲
python3 scripts/tcm_proofreader.py --course shanghanlun --start 1 --end 30 --batch

# 处理 黄帝内经 第 37-45 讲
python3 scripts/tcm_proofreader.py --course neijing --start 37 --end 45 --batch

# 处理 伤寒明理论 全部
python3 scripts/tcm_proofreader.py --course minglilun --batch
```

### Dry-run 预览

```bash
# 列出将被处理的文件,不实际调用 API
python3 scripts/tcm_proofreader.py --course neijing --start 37 --end 45
```

### 命令行参数

| 参数 | 含义 | 默认值 |
|---|---|---|
| `--course <名>` | 课程: `shanghanlun` / `neijing` / `minglilun` | 必填 |
| `--single <文件>` | 处理单个文件 | — |
| `--batch` | 实际执行(dry-run 默认) | — |
| `--start <N>` | 起始文件序号 | 1 |
| `--end <M>` | 结束文件序号 | 末尾 |
| `--config <路径>` | 配置文件 | `config.json` |
| `--list` | 列出可处理文件 | — |

## 文件结构

```
tcm-proofreading/
├── SKILL.md                              # 本文件
├── README.md                             # 项目总览
├── LICENSE                               # MIT 许可证
├── requirements.txt                      # Python 依赖(可选)
├── config_template.json                  # 配置模板
├── references/                           # 提示词文件(四门课程独立)
│   ├── prompt_shanghanlun.txt            # 伤寒论 prompt
│   ├── prompt_neijing.txt                # 黄帝内经 prompt(最强约束)
│   ├── prompt_minglilun.txt              # 伤寒明理论 prompt
│   ├── prompt_shennong.txt               # 神农本草经 prompt
│   ├── case_2026_07_13.md                # 实战案例:黄帝内经 037-045 共 9 篇
│   ├── batch_progress_monitoring.md      # 进程监控经验
│   └── output_size_diagnosis.md          # 字数减少问题诊断
├── scripts/
│   ├── tcm_proofreader.py                # 主校对脚本(支持四门 + 智能配置)
│   └── README.md                          # 脚本说明
└── examples/                             # 示例文件(可扩展)
    ├── shanghanlun_example.txt            # 占位(用户自行添加)
    ├── neijing_example.txt                # 占位(用户自行添加)
    └── minglilun_example.txt              # 占位(用户自行添加)
```

## 实测性能(医林独啸斋·9 个黄帝内经文件)

| 输入字数 | 响应时间 | 文件 |
|---|---:|---|
| 7,000 字符 | ~80 秒 | 平人气象论系列 |
| 11,000 字符 | ~120 秒 | 玉机真脏论丙 |
| 15,000 字符 | ~150 秒 | 脉要精微论丙、丁 |
| 18,000 字符 | ~200 秒 | 平人气象论丙 |

**模型:** deepseek-v4-pro
**并发限制:** 500(本工具单并发调用,不受限)
**输出上限:** 384K tokens

## 字数变化说明(必读)

⚠️ **重要**:本工具校对的输出,**报告字数(用 Python `len()`)可能比原文少 5-15%**,但**实际讲课内容不仅没少,还增加了 5-10%**。

原因是:
- 原语音转写稿有**大量单字行**(`果`、`养`、`禾`、`茶` 等),这是语音识别软件的 bug
- 工具自动合并单字行到段落中,导致换行符减少 → `len()` 数字减少
- 但**真实讲课内容字符数(去除换行后)对比,实际 +5-10%**

详细诊断见 `references/output_size_diagnosis.md`。

## 触发词

- 「中医讲稿校对」「张驰老师讲稿整理」「语音转写稿整理」
- 「伤寒论校对」「黄帝内经校对」「伤寒明理论校对」「神农本草经校对」
- 「素问」「灵枢」「本经」「原文补全」「条文补全」
- 「37 脉要精微论丙」「古文同音字修复」「【原文】格式」
- 「徇齐」「敦敏」「耍而散」等内经常见错别字
- 「陶弘景」「皇甫谧」「孙星衍」等神农本草经常引人物

## 故障排除

| 问题 | 解决方案 |
|---|---|
| `config.json 未找到` | 工具会自动 fallback 到 config_template.json |
| `检测到 api_key 是占位符` | 把 config.json 的 api_key 替换为真实 key |
| 输出有「好的,我来整理...」开场白 | 该课程 prompt 没有「严格输出格式约束」段 |
| 输出用 `**原文**` 而非 `【原文】` | 该课程 prompt 没有强制【原文】格式(伤寒明理论默认用加粗) |
| 字数减少 15%+ | 单字行太多被合并,可手动后处理 |
| API 响应慢 | V4 Pro 对 15K+ 字符需要 2-3 分钟 |
| `macOS SSL 证书错误` | 本工具用 curl 调用 API,不依赖 Python requests |

## 版本

- **v2.1(2026-07-18)** — 新增《神农本草经》支持(prompt_shennong.txt + case-shennong.md),共 4 门课程
- **v2.0(2026-07-17)** — 整合本地 tcm-neijing-proofreading + 远端 tcm-proofreading 仓库内容,支持三门课程,引入智能配置 + dry-run + 范围批处理 + macOS SSL workaround
- **v1.0(2025-05-09)** — 远端 erikgqp8645/tcm-proofreading 初版,只支持单文件 .srt + 单课程(伤寒明理论)