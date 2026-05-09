# 中医讲稿校对工具

一个用于整理中医课程语音转写稿的自动化工具，支持《伤寒论》《黄帝内经》《伤寒明理论》三门经典课程的智能校对和润色。

## ✨ 特性

- **三课程支持**：内置针对三门经典课程的优化提示词
- **智能校对**：精准修正中医术语、典籍名称、医家姓名
- **原文补全**：自动识别并补全《伤寒论》条文、《黄帝内经》原文
- **同音字修复**：修复语音识别导致的文言文错别字
- **保留原意**："润色"而非"精简"，保持讲者原始风格
- **批量处理**：支持单个文件或整个目录批量处理

## 📁 项目结构

```
中医讲稿校对工具/
├── tcm_proofreader.py          # 主程序（通用工具）
├── configs/                    # 配置目录
│   ├── shanghanlun.json        # 伤寒论配置
│   ├── neijing.json            # 黄帝内经配置
│   └── minglilun.json          # 伤寒明理论配置
├── prompts/                    # 提示词目录
│   ├── shanghanlun_prompt.txt  # 伤寒论提示词（补全条文）
│   ├── neijing_prompt.txt      # 黄帝内经提示词（修复同音字）
│   └── minglilun_prompt.txt    # 伤寒明理论提示词（润色保留风格）
├── examples/                   # 示例文件
│   ├── shanghanlun_example.srt
│   ├── neijing_example.srt
│   └── minglilun_example.srt
├── scripts/                    # 原始处理脚本（参考）
├── requirements.txt            # Python依赖
├── README.md                   # 本说明文件
└── LICENSE                     # MIT许可证
```

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置API密钥

根据您使用的课程，选择对应的配置文件：

```bash
# 复制并编辑配置文件
cp configs/shanghanlun.json configs/config.json
# 编辑config.json，填入您的DeepSeek API密钥
```

**DeepSeek API配置示例：**
```json
{
  "api_host": "https://api.deepseek.com",
  "api_key": "YOUR_API_KEY_HERE",
  "model": "deepseek-v4-pro",
  "output_dir": "整理后"
}
```

### 3. 使用示例

#### 伤寒论讲稿整理
```bash
# 处理单个SRT文件
python tcm_proofreader.py example.srt \
  -p prompts/shanghanlun_prompt.txt \
  -c configs/shanghanlun.json

# 批量处理目录
python tcm_proofreader.py /path/to/shanghanlun_srt/ \
  -p prompts/shanghanlun_prompt.txt \
  -c configs/shanghanlun.json
```

#### 黄帝内经讲稿整理
```bash
python tcm_proofreader.py example.srt \
  -p prompts/neijing_prompt.txt \
  -c configs/neijing.json
```

#### 伤寒明理论讲稿整理
```bash
python tcm_proofreader.py example.srt \
  -p prompts/minglilun_prompt.txt \
  -c configs/minglilun.json
```

## 📝 各课程提示词特点

### 伤寒论（shanghanlun_prompt.txt）
- **核心任务**：识别条文编号，补全《伤寒论》原文
- **引用格式**：【XX条】原文内容...
- **处理重点**：方证、证候、条文编号

### 黄帝内经（neijing_prompt.txt）
- **核心任务**：修复文言文同音字错误，凸显经典原文
- **引用格式**：【原文：...】独立行展示
- **特殊处理**：为篇名添加《》书名号，修复古文错别字

### 伤寒明理论（minglilun_prompt.txt）
- **核心任务**：润色而非精简，保留成无己"何以明之"论述结构
- **专业术语**：精准校正中医典籍、医家姓名
- **经典加粗**：《伤寒论》《内经》原文加粗显示

## 🔧 配置文件说明

每个配置文件包含以下字段：

| 字段 | 说明 | 示例值 |
|------|------|--------|
| `api_host` | DeepSeek API端点 | `https://api.deepseek.com` |
| `api_key` | 您的API密钥 | `sk-xxx...` |
| `model` | 模型名称 | `deepseek-v4-pro` |
| `output_dir` | 输出目录名 | `整理后` |

## 🎯 处理流程

```
SRT字幕 → 文本提取 → API校对 → Markdown文档
```

1. **文本提取**：从SRT格式中提取纯文本
2. **API调用**：使用对应课程的提示词进行智能校对
3. **格式转换**：保存为Markdown格式，包含适当的加粗、分段
4. **日志记录**：保存处理统计信息

## 📊 输出示例

### 伤寒论输出
```
【65条】发汗后，其人脐下悸者，欲作奔豚，茯苓桂枝甘草大枣汤主之。

好，我们看一下原文。茯苓桂枝甘草大枣……论原文第多少条了？六十五。哎，六十五。
```

### 黄帝内经输出
```
【原文：昔在黄帝，生而神灵，弱而能言，幼而徇齐，长而敦敏，成而登天。】

讲《上古天真论》：他讲的就是轩辕氏，从他小的时候，他生而禀赋不同的...
```

### 伤寒明理论输出
```
好了，我们继续学习《伤寒明理论》。上次我们从三首歌诀梳理了伤寒寒热方面的要点...

歌诀内容：**"表邪自汗恶风多，自汗调营卫解和，漏汗亡阳真武正"**
```

## 🔄 批量处理

对于大量文件（70个伤寒论文件、34个黄帝内经文件、10个伤寒明理论文件），建议：

```bash
# 伤寒论批量处理
python tcm_proofreader.py /path/to/伤寒论_srt/ \
  -p prompts/shanghanlun_prompt.txt \
  -c configs/shanghanlun.json \
  -o /path/to/output/

# 黄帝内经批量处理
python tcm_proofreader.py /path/to/黄帝内经_srt/ \
  -p prompts/neijing_prompt.txt \
  -c configs/neijing.json \
  -o /path/to/output/
```

**处理时间估算：**
- 伤寒论：~3分钟/文件，70个文件约3.5小时
- 黄帝内经：~5分钟/文件，34个文件约2.8小时
- 伤寒明理论：~4分钟/文件，10个文件约40分钟

## 🛠️ 提示词定制

您可以根据需要修改 `prompts/` 目录下的提示词文件。每个提示词都包含：
1. **角色定义**：中医文献整理专家
2. **核心任务**：针对特定课程的整理目标
3. **工作流程**：详细的整理步骤
4. **格式要求**：输出格式规范
5. **示例**：输入输出示例

## 📋 依赖项

- Python 3.8+
- requests>=2.25.0
- certifi>=2022.12.0

## 🤝 贡献

欢迎通过以下方式贡献：
1. 提交Issue报告问题或建议
2. 提交Pull Request改进代码
3. 分享您的使用经验
4. 优化提示词

## 📄 许可证

本项目采用 [MIT License](LICENSE) 许可证。

## 🙏 致谢

- 感谢张弛老师提供的《伤寒论》《黄帝内经》《伤寒明理论》课程内容
- 感谢DeepSeek提供的大语言模型API
- 感谢所有中医传承者的贡献

## 📞 联系方式

如有问题或建议，请通过GitHub Issues联系。