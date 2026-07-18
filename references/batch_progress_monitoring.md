# 批量 API 任务进度监控 · process.poll 的局限与替代

## 现象

跑 `python3 scripts/proofread_neijing.py --start 37 --end 45 --batch` 时,
用 Hermes 的 `process.poll` 跟踪进度,**`output_preview` 不实时刷新**。

例如:
- 09:00:00 启动 → status: running
- 09:00:30 poll → 看到 `[15:46:29] 处理: 037 ...`
- 09:01:30 poll → 仍然显示 `[15:46:29] 处理: 037 ...` (没变化)
- 09:02:30 poll → 仍然显示同样的内容
- 09:03:00 才看到 `[15:48:30] 处理: 038 ...`(已经是 2 分钟后)

**新文件其实已经在 09:01:30 就写完了,但 poll 不刷新。**

## 原因

`process.poll` 返回的 `output_preview` 是**进程 stdout 的累计快照**,
但 Python 的 stdout 在没有 `\n` 时不刷新(默认 line-buffered),所以 DeepSeek
API 响应回来之前脚本**根本不 print 任何内容**。

脚本代码:
```python
print(f"  输出长度: {len(result)} 字符 ...")
print(f"  ✓ 已保存: {output_path}")
```

这两个 print 都只在 API 响应完之后才触发。在那之前,stdout 是空的(或只有上次的内容)。

## 正确的进度跟踪方式

**不要依赖 `process.poll`。用文件系统监控:**

```bash
# 定期查看最新生成的文件
ls -lt /Users/applemima1111/AiCoding/张弛老师讲稿/整理后/黄帝内经/ | head -10
```

或者用 `stat` 看 mtime:
```bash
stat -f "%Sm %z %N" /path/to/output/4*.md
```

**也可以监控进程 CPU 时间**(脚本在等 API 时几乎不耗 CPU):

```bash
ps -p <PID> -o pid,etime,stat,command
```

如果 CPU 一直是 `0:00.0X`,说明在等 I/O(正常),如果在算(持续累计),说明真在处理。

## 最佳实践

**跑批量任务时,这样跟踪:**

```bash
# 启动
python3 scripts/proofread_neijing.py --start 37 --end 45 --batch 2>&1 &
PID=$!

# 每 30-60 秒轮询一次
while true; do
    echo "=== $(date '+%H:%M:%S') ==="
    ps -p $PID -o etime,stat,%cpu 2>/dev/null || { echo "进程结束"; break; }
    ls -lt /output/dir/ | head -5
    sleep 30
done
```

或在脚本里**主动用 stderr(无缓冲)打印心跳**:

```python
import sys
# 每 5 秒往 stderr 打一次心跳
import threading, time
def heartbeat():
    while True:
        sys.stderr.write(f"\r[心跳] {time.strftime('%H:%M:%S')} 等待 API ...\n")
        sys.stderr.flush()
        time.sleep(5)
threading.Thread(target=heartbeat, daemon=True).start()
```

## 文件 mtime 推断模式

在本次会话中,**用文件 mtime 推断进度更准**:

| 时间 | mtime 推断 | 进程 stdout 推断 |
|---|---|---|
| 09:01:30 | 037 文件 mtime 更新 ✓ | 还是看不到 |
| 09:02:30 | 038 文件 mtime 更新 ✓ | 第一次看到 037 完成 |
| 09:03:30 | 039 文件 mtime 更新 ✓ | 第一次看到 038 完成 |

**结论:文件 mtime 是真实事件的真相,stdout 缓存 30-60 秒。**

## 下次改进

可以扩展 `proofread_neijing.py`,在每个文件处理后**主动 flush**:

```python
print(f"  ✓ 已保存: {output_path}", flush=True)
```

加 `flush=True` 可以让 stdout 立即可见,但仍然改变不了 Python 默认的 line-buffering。
**真正的解决:用 stderr**(完全 unbuffered)或者加 `python -u` 启动参数。