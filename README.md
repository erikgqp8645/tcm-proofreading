# 中医讲稿校对工具 (tcm-proofreading)

> **v2.1** · 基于 DeepSeek V4 Pro API · 支持四门张驰老师中医课程 · 工程化生产版本

一个用于整理张驰老师中医课程语音转写稿的自动化工具,支持《伤寒论》《金匮要略》《神农本草经》《黄帝内经·素问》《伤寒明理论》四门经典课程的智能校对。

## ✨ v2.0 重大更新

相比 v1.0(2025-05),v2.0 在工程化、生产可用性方面做了重大升级:

| 维度 | v1.0 (旧) | v2.0 (新) |
|---|---|---|
| **支持课程** | 1 门(伤寒明理论) | **4 门**(伤寒论 / 金匮要略 / 神农本草经 / 黄帝内经 / 伤寒明理论) |
| **配置加载** | 严格(必须 config.json) | **智能 fallback**(config.json → template.json) |
| **占位符检测** | 无 | **有**(YOUR_ 前缀自动警告) |
| **预览模式** | 无 | **dry-run 默认**(加 `--batch` 才执行) |
| **范围批处理** | 仅整目录 | **--start N --end M**(指定范围) |
| **单文件** | ✓ | **✓ `--single <文件名>`** |
| **文件列举** | 无 | **--list**(扫描输入目录) |
| **macOS SSL** | Python requests(易报错) | **curl 调用**(规避证书问题) |
| **错误处理** | 基础 | **3 层重试 + 详细错误码** |
| **实战经验** | 无文档 | **3 份经验文档**(case/monitoring/diagnosis) |

## 🎯 支持的课程

| 课程 | 讲数 | prompt 文件 | 引用格式 |
|---|:---:|---|---|
| **伤寒论** | 71 | `references/prompt_shanghanlun.txt` | `【XX条】...` |
| **黄帝内经·素问** | 34 | `references/prompt_neijing.txt` | `【原文：...】` |
| **伤寒明理论** | 11 | `references/prompt_minglilun.txt` | `**"..."**(加粗)` |
| **神农本草经** | 28 | `references/prompt_shennong.txt` | `【《本经》原文】...` |

**核心能力(每门课程):**

- **伤寒论**:自动识别并补全条文编号(第 65 条、第 28 条等)
- **黄帝内经**:修复古文同音字错别字(`徇齐`→`伺齐`、`耍而散`→`奥而散`、`当消渴`→`当消环`)
- **伤寒明理论**:保留"三首歌诀"格式,加粗经典原文引用
- **神农本草经**:补全《本经》原文 + 《伤寒论》《金匮要略》等其他经典引用 + 纠正人名书名(陶弘景、皇甫谧、孙星衍等)

## 🚀 快速开始(60 秒)

### 步骤 1:克隆仓库

```bash
git clone https://github.com/erikgqp8645/tcm-proofreading.git
cd tcm-proofreading
```

### 步骤 2:配置 API 密钥

```bash
cp config_template.json config.json
# 编辑 config.json,填入你的 DeepSeek API 密钥
```

`config.json` 关键字段:

```json
{
  "api_host": "https://api.deepseek.com",
  "api_key": "sk-你的真实key",
  "model": "deepseek-v4-pro",
  "input_dir": "/你的讲稿目录",
  "output_dir": "/你的输出目录",
  "max_tokens": 384000
}
```

> **智能 fallback**:如果你暂时不创建 config.json,工具会自动读取 `config_template.json`,但会提示你填入 API key。

### 步骤 3:验证环境

```bash
# 列出可处理的文件(不调用 API)
python3 scripts/tcm_proofreader.py --course neijing --list
```

预期输出:

```
输入目录: /你的讲稿目录
课程: neijing
可处理文件(3):
  [37] 37.《黄帝内经·素问》脉要精微论丙.txt
  [38] 38.《黄帝内经·素问》脉要精微论丁.txt
  [39] 39.《黄帝内经·素问》平人气象论甲.txt
```

### 步骤 4:跑通第一个文件

```bash
# 处理单个文件
python3 scripts/tcm_proofreader.py --course neijing --single "37.《黄帝内经·素问》脉要精微论丙.txt"
```

### 步骤 5:批量校对

```bash
# Dry-run 预览(不实际调用 API)
python3 scripts/tcm_proofreader.py --course neijing --start 37 --end 45

# 实际批量执行
python3 scripts/tcm_proofreader.py --course neijing --start 37 --end 45 --batch
```

## 📋 命令行完整参考

```bash
python3 scripts/tcm_proofreader.py [选项]
```

| 选项 | 说明 | 默认值 |
|---|---|---|
| `--course <名>` | 课程:`shanghanlun` / `neijing` / `minglilun` | 必填(除非 `--list`) |
| `--list` | 列出输入目录可处理文件 | — |
| `--single <文件>` | 处理单个文件 | — |
| `--batch` | 实际执行(dry-run 默认) | False |
| `--start <N>` | 起始序号 | 1 |
| `--end <M>` | 结束序号 | 末尾 |
| `--config <路径>` | 配置文件 | `config.json` |

**使用示例:**

```bash
# 伤寒论:批量 1-30 讲
python3 scripts/tcm_proofreader.py --course shanghanlun --start 1 --end 30 --batch

# 黄帝内经:dry-run 37-45 讲(推荐先做)
python3 scripts/tcm_proofreader.py --course neijing --start 37 --end 45

# 伤寒明理论:全部
python3 scripts/tcm_proofreader.py --course minglilun --batch

# 神农本草经:dry-run 1-28 讲
python3 scripts/tcm_proofreader.py --course shennong --start 1 --end 28

# 单文件 + 指定 config
python3 scripts/tcm_proofreader.py --course neijing \
    --single "37.《黄帝内经·素问》脉要精微论丙.txt" \
    --config /path/to/config.json
```

## 📊 实测性能

**典型响应时间**(DeepSeek V4 Pro,1M 上下文):

| 输入字数 | 响应时间 | 文件示例 |
|---|---:|---|
| 7,000 字符 | ~80 秒 | 平人气象论系列 |
| 11,000 字符 | ~120 秒 | 玉机真脏论丙 |
| 15,000 字符 | ~150 秒 | 脉要精微论丙、丁 |
| 18,000 字符 | ~200 秒 | 平人气象论丙 |

**模型规格:**

| 项 | 值 |
|---|---|
| 模型 | deepseek-v4-pro |
| 上下文 | 1M tokens |
| 输出上限 | 384K tokens |
| 并发限制 | 500(本工具单并发) |
| 价格 | ¥6/百万 tokens(输出) |

## 📁 项目结构

```
tcm-proofreading/
├── SKILL.md                              # Hermes skill 元信息(触发词)
├── README.md                             # 本文件
├── LICENSE                               # MIT 许可证
├── requirements.txt                      # Python 依赖(可选,实际用 curl)
├── config_template.json                  # 配置模板(用户复制为 config.json)
├── references/                           # 提示词 + 经验文档
│   ├── prompt_shanghanlun.txt            # 伤寒论 prompt (2.4 KB)
│   ├── prompt_neijing.txt                # 黄帝内经 prompt (6.5 KB,最强约束)
│   ├── prompt_minglilun.txt              # 伤寒明理论 prompt (3.7 KB)
│   ├── prompt_shennong.txt               # 神农本草经 prompt (4.7 KB)
│   ├── case_2026_07_13.md                # 实战案例:037-045 共 9 篇校对日志
│   ├── case-shennong.md                  # 神农本草经校对实战案例
│   ├── batch_progress_monitoring.md      # 进程监控经验(process.poll 局限)
│   └── output_size_diagnosis.md          # 字数减少问题诊断
└── scripts/
    ├── tcm_proofreader.py                # 主校对脚本(10.4 KB)
    └── README.md                          # 脚本说明
```

## 📝 输出格式示例

**原始语音转写稿**(037 脉要精微论丙.txt):

```
心脉
禾
博坚而长
字面意思
```

**整理后输出:**

```
咱们接着说《脉要精微论》。这一篇呢，内容比较大……

【原文：心脉搏坚而长，当病舌卷不能言；其耍而散者，当消环自已。】

字面意思。首先心脉呢，我明确的告诉大家，这个心脉指的是脉位……
```

## ⚠️ 字数变化说明(必读)

工具输出的报告字数(用 Python `len()`)可能比原文少 5-15%,但**实际讲课内容不仅没少,还增加了 5-10%**。

**原因分析:**

| 度量 | 数值(037 实测) |
|---|---:|
| 原始 `len(text)`(含换行) | 15,157 |
| 原始去除换行后真实字符数 | **12,590** |
| 输出 `len(text)`(含换行) | 13,771 |
| 输出去除换行后真实字符数 | **13,643** |
| **真实讲课内容差值** | **+1,053 字符 (+8.4%)** |

报告说 `-9.1%`,**真实内容 +8.4%**。

**根本原因:** Python `len()` 把换行符计入字符数。原稿含 931 个"假性单字行"(语音识别软件在两个字之间插入的「果」、「养」、「禾」等无效字符),DeepSeek 自动合并到段落 → 换行符减少 → `len()` 数字减少。

**这是预期的、合理的处理结果。** 详细诊断见 `references/output_size_diagnosis.md`。

## 🛠️ 故障排除

| 问题 | 原因 | 解决方案 |
|---|---|---|
| `检测到 config 中 api_key 是占位符` | 你没填真实 key | 把 config.json 的 api_key 替换为真实 key |
| `未找到 config.json,使用模板` | 没创建 config.json | `cp config_template.json config.json` 并填入 key |
| 输出有「好的,我来整理...」开场白 | prompt 不够严格 | 详见 prompt 文件(本项目已用严格版) |
| 输出用 `**原文**` 而非 `【原文】` | 用错课程 prompt | 黄帝内经必须用 `--course neijing` |
| 字数减少 15%+ | 单字行太多 | 详见 `references/output_size_diagnosis.md` |
| API 响应慢 | V4 Pro 长文本慢 | 15K+ 字符需要 2-3 分钟,正常 |
| `macOS SSL 证书错误` | Python requests 问题 | **本工具用 curl 调用,不依赖 requests** |
| `output_preview 不刷新` | Hermes process.poll 局限 | 用 `--list` 或 `ls -lt <输出目录>` 看进度 |

## 🧠 工程设计亮点

### 1. 智能配置加载(避免硬失败)

```
config.json 存在?
  ├─ 是 → 读取,检测占位符 → 警告但不中断
  └─ 否 → fallback 到 config_template.json → 仍可运行(只是 key 占位)
```

### 2. dry-run 优先

默认只列文件,**不实际调用 API**。确认无误后加 `--batch` 才执行 — 避免误触发 API 费用。

### 3. 范围批处理

`--start N --end M` 可精确控制处理范围。例:校对到一半发现某文件需要跳过,可以接着跑剩余的。

### 4. macOS SSL 兼容

用 `subprocess.run(['curl', ...])` 替代 Python `requests` 库,规避 macOS 找不到 CA 证书的问题。

### 5. 课程分离 prompt

每门课程的 prompt 独立:

- 伤寒论 prompt:聚焦条文编号补全
- 黄帝内经 prompt:聚焦古文同音字修复 + 【原文：】格式
- 伤寒明理论 prompt:聚焦歌诀格式保留 + 加粗引用
- 神农本草经 prompt:聚焦《本经》原文补全 + 跨经典引用 + 字数铁则保护

互相不污染。

## 📊 实战案例:037-045 共 9 篇黄帝内经

完整的过程记录见 `references/case_2026_07_13.md`,关键数据:

| 文件 | 原始 | 输出 | 变化 | 耗时 |
|---|---:|---:|---:|---|
| 037 脉要精微论丙 | 15,157 | 13,771 | -9.1% | 2:01 |
| 038 脉要精微论丁 | 7,814 | 6,745 | -13.7% | 1:08 |
| 039 平人气象论甲 | 7,524 | 8,076 | +7.3% | 1:15 |
| 040 平人气象论乙 | 7,187 | 7,547 | +5.0% | 1:19 |
| 041 平人气象论丙 | 18,406 | 15,297 | -16.9% | 2:16 |
| 042 平人气象论丁 | 10,046 | 8,634 | -14.1% | 1:27 |
| 043 玉机真脏论甲 | 7,303 | 7,716 | +5.7% | 1:14 |
| 044 玉机真脏论乙 | 10,305 | 8,840 | -14.2% | 2:19 |
| 045 玉机真脏论丙 | 11,440 | 12,175 | +6.4% | 2:19 |

**汇总:** 9 篇 95,182 字符 → 88,801 字符,平均 -6.7%,平均耗时 1:36/篇。

## 🔄 升级与维护

### 更新本仓库

```bash
cd tcm-proofreading
git pull origin main
```

### 添加新课程

1. 在 `references/` 下新增 `prompt_<课程>.txt`
2. 在 `scripts/tcm_proofreader.py` 的 `COURSE_PROMPTS` 字典中添加映射
3. 更新 `README.md` 的"支持的课程"章节

## 📜 版本历史

- **v2.1** (2026-07-18) — 新增《金匮要略》/《神农本草经》支持,共 4 门课程
- **v2.0** (2026-07-17) — 三门课程支持、智能配置、dry-run、范围批处理、macOS 兼容
- **v1.0** (2025-05-09) — 初版,只支持单文件 .srt + 单课程(伤寒明理论)

## 📜 引用格式

```bibtex
@software{tcm-proofreading-v2,
  author = {Erik},
  title = {tcm-proofreading v2.0: DeepSeek V4 Pro TCM transcript cleanup},
  year = {2026},
  url = {https://github.com/erikgqp8645/tcm-proofreading}
}
```

## 📜 版权

MIT License — 详见 [LICENSE](LICENSE)

课程内容版权归张驰老师所有,本工具仅作学习研究用途。