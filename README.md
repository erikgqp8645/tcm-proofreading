# 中医讲稿校对工具(tcm-proofreading)

基于 DeepSeek V4 Pro API,对张驰老师系列中医课程的语音转写稿进行智能校对,自动修复语音识别错误并补全经典原文。

**支持的课程:**
- 《伤寒论》(71 讲) — 补全条文编号
- 《黄帝内经·素问》(34 讲) — 修复古文同音字错别字
- 《伤寒明理论》(11 讲) — 保留歌诀格式,加粗经典原文

## ✨ 核心特性

- **三课程支持**:内置针对三门经典课程的优化提示词(各自独立)
- **智能校对**:精准修正中医术语、典籍名称、医家姓名
- **原文补全**:自动识别并补全《伤寒论》条文、《黄帝内经》原文、《伤寒明理论》歌诀
- **同音字修复**:修复语音识别导致的文言文错别字(例:`徇齐`→`伺齐`、`耍而散`→`奥而散`)
- **保留原意**:"润色"而非"精简",保持讲者原始风格
- **批量处理**:支持单文件、范围批处理(`--start N --end M`)、dry-run 预览
- **macOS 友好**:用 `curl` 调用 API,规避 Python requests 的 SSL 证书问题

## 📁 项目结构

```
tcm-proofreading/
├── SKILL.md                              # Skill 元信息(触发词)
├── README.md                             # 本文件
├── LICENSE                               # MIT 许可证
├── requirements.txt                      # Python 依赖
├── config_template.json                  # 配置模板(用户复制为 config.json)
├── references/                           # 提示词文件(三门课程独立)
│   ├── prompt_shanghanlun.txt            # 伤寒论 prompt
│   ├── prompt_neijing.txt                # 黄帝内经 prompt
│   ├── prompt_minglilun.txt              # 伤寒明理论 prompt
│   ├── case_2026_07_13.md                # 实战案例(9 篇黄帝内经批量校对)
│   ├── batch_progress_monitoring.md      # 进程监控经验
│   └── output_size_diagnosis.md          # 字数减少问题诊断
├── scripts/
│   ├── tcm_proofreader.py                # 主校对脚本
│   └── README.md                          # 脚本说明
└── examples/                             # 示例文件(可扩展)
```

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

(可选,实际只需要 `curl` 命令)

### 2. 配置 API 密钥

```bash
cp config_template.json config.json
# 编辑 config.json,填入你的 DeepSeek API 密钥:
# "api_key": "sk-xxxxxxxxxxxxxxxxxxxxx"
```

### 3. 校对讲稿

```bash
# 单文件
python3 scripts/tcm_proofreader.py --course neijing --single "37.《黄帝内经·素问》脉要精微论丙.txt"

# 批量(37-45 共 9 篇)
python3 scripts/tcm_proofreader.py --course neijing --start 37 --end 45 --batch

# Dry-run 预览(不实际调用 API)
python3 scripts/tcm_proofreader.py --course neijing --start 37 --end 45

# 列出可处理的文件
python3 scripts/tcm_proofreader.py --course shanghanlun --list
```

## 📚 各课程引用格式对比

| 课程 | 原文引用格式 | 示例 |
|---|---|---|
| 伤寒论 | `【XX条】原文内容...` | `【65条】发汗后,其人脐下悸者,欲作奔豚,茯苓桂枝甘草大枣汤主之。` |
| 黄帝内经·素问 | `【原文：...】` | `【原文：昔在黄帝，生而神灵，弱而能言，幼而徇齐，长而敦敏，成而登天。】` |
| 伤寒明理论 | `**"原文内容"**`(加粗) | **"阳者卫外而为固也"** |

## 📊 实测性能

| 输入字数 | 响应时间 | 文件示例 |
|---|---:|---|
| 7,000 字符 | ~80 秒 | 平人气象论系列 |
| 11,000 字符 | ~120 秒 | 玉机真脏论丙 |
| 15,000 字符 | ~150 秒 | 脉要精微论丙、丁 |
| 18,000 字符 | ~200 秒 | 平人气象论丙 |

**模型:** deepseek-v4-pro
**并发限制:** 500(单并发调用不受限)
**输出上限:** 384K tokens

## ⚠️ 字数变化说明

⚠️ 报告字数(`len()`)可能减少 5-15%,但**实际讲课内容(去除换行后)实际增加 5-10%**。

原因:语音转写稿有大量单字行(`果`、`养`、`禾`),工具自动合并到段落 → 换行符减少 → `len()` 数字减少。详细诊断见 `references/output_size_diagnosis.md`。

## 🛠️ 故障排除

| 问题 | 解决方案 |
|---|---|
| `config.json 未找到` | 工具会自动 fallback 到 config_template.json |
| `检测到 api_key 是占位符` | 把 config.json 的 api_key 替换为真实 key |
| 输出有「好的,我来整理...」开场白 | 该课程 prompt 不严格,可手动修 prompt 或后处理 |
| 字数减少 15%+ | 单字行太多被合并,可手动后处理 |
| API 响应慢 | V4 Pro 对 15K+ 字符需要 2-3 分钟 |
| macOS SSL 证书错误 | 本工具用 curl 调用,不依赖 Python requests |

## 📜 引用格式

```
@software{tcm-proofreading,
  author = {Erik},
  title = {tcm-proofreading: DeepSeek V4 Pro TCM transcript cleanup},
  year = {2026},
  url = {https://github.com/erikgqp8645/tcm-proofreading}
}
```

## 📜 版权

MIT License - 详见 [LICENSE](LICENSE)
课程内容版权归张驰老师所有,本工具仅作学习研究用途。