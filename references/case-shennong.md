# 神农本草经校对案例

## 项目概况
- **课程**: 张弛老师《神农本草经》讲稿
- **来源**: 思源笔记「张驰」笔记本 → 「神农本草经」文件夹
- **文档数**: 28 篇（001-029，无020）
- **输出**: 思源笔记「张驰 → 神农本草经」（校对后版本）

## 完整流程

### 1. 创建 Prompt
基于伤寒论 prompt 改造，主要差异：
- 核心任务改为补全《本经》原文（而非伤寒论条文）
- 增加补全《伤寒论》《金匮要略》《内经》《难经》等引用
- 增加人名书名纠正列表（陶弘景、皇甫谧、孙星衍等）
- **增加字数保护铁则**：校对后字数必须 >= 原始字数

### 2. 导出与校对
```bash
# 从思源笔记导出并批量校对
cd ~/.hermes/skills/deepseek-tcm-proofreading
python scripts/proofread_shennong.py --batch
```

### 3. 字数对比
校对完成后必须检查字数增减：
```bash
python scripts/proofread_all.py  # 输出字数对比汇总表
```

### 4. 繁简转换
DeepSeek API 输出可能包含繁体字，需批量转换：
```python
trad_to_simp = {'經': '经', '論': '论', '傷': '伤', ...}
for trad, simp in trad_to_simp.items():
    content = content.replace(trad, simp)
```

### 5. 上传回思源笔记
```bash
# 使用 mcporter 上传到指定笔记本
mcporter call siyuan-mcp-sisyphus.create_doc notebook=<ID> path=/文档名 markdown=<内容>
```

## 关键教训

### max_tokens 设置
- DeepSeek V4 Pro 支持 384K tokens 输出
- 初始设置 65536 导致长文档被截断
- 必须设为 384000

### 原始文档检查
- 007.甘草、干地黄 原始文档有重复内容（59K vs 正常11K）
- 导致校对后字数损失 43%
- **教训**: 校对前检查原始文档字数是否合理

### 字数保护
- 用户明确要求：除非必要，否则不删除文字
- Prompt 中必须强调「字数只增不减」
- 校对后必须输出字数对比统计

### SSL 证书问题
- macOS 上 Python requests 找不到 CA 证书
- 解决方案：使用 curl 替代 openai 库

## 结果统计
```
原始总计: 1,319,571 字节
校对总计: 1,329,000 字节
总增减:   +9,429 字节 (+0.7%)
```

## 文件清单
- `references/prompt_shennong.txt` — 神农本草经校对 prompt
- `scripts/proofread_shennong.py` — 从思源笔记导出并校对
- `scripts/proofread_all.py` — 全部重新校对 + 字数对比汇总
- `scripts/proofread_retry.py` — 对字数损失严重的文档加强重试
- `scripts/proofread_007.py` — 单篇文档校对模板
