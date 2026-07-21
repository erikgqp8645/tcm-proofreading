#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
tcm-proofreading · 张驰老师中医课程讲稿校对主脚本
支持三门课程(伤寒论 / 黄帝内经·素问 / 伤寒明理论)
使用 DeepSeek V4 Pro API 进行智能校对。

工程特性:
- 用 curl 调用 API(规避 macOS Python requests SSL 问题)
- 智能配置加载(config.json → config_template.json fallback + 占位符检测)
- dry-run 预览(默认) + --batch 实际执行
- 范围批处理(--start N --end M)
- 单文件处理(--single <file>)
- 三门课程独立 prompt(自动按课程选择)
"""

import os, sys, json, time, re, subprocess
from pathlib import Path
from datetime import datetime

SCRIPT_DIR = Path(__file__).parent
SKILL_DIR = SCRIPT_DIR.parent
DEFAULT_CONFIG_PATH = SKILL_DIR / 'config.json'
TEMPLATE_CONFIG_PATH = SKILL_DIR / 'config_template.json'
PROMPTS_DIR = SKILL_DIR / 'references'

# 四门课程对应 prompt 文件名
COURSE_PROMPTS = {
    'shanghanlun': 'prompt_shanghanlun.txt',   # 伤寒论
    'neijing': 'prompt_neijing.txt',            # 黄帝内经·素问
    'minglilun': 'prompt_minglilun.txt',        # 伤寒明理论
    'shennong': 'prompt_shennong.txt',          # 神农本草经
}


def load_config(config_path=None):
    """智能加载 config.json"""
    path = Path(config_path) if config_path else DEFAULT_CONFIG_PATH

    if path.exists():
        with open(path, 'r', encoding='utf-8') as f:
            cfg = json.load(f)
        api_key = cfg.get('api_key', '')
        if api_key.startswith('YOUR_') or not api_key:
            print(f"⚠️  检测到 config 中 api_key 是占位符({api_key})")
            print(f"   请将 {path} 中的 api_key 替换为真实 DeepSeek API key")
            print(f"   参考 {TEMPLATE_CONFIG_PATH} 中的格式")
        return cfg

    if TEMPLATE_CONFIG_PATH.exists():
        print(f"⚠️  未找到 {path},使用模板 {TEMPLATE_CONFIG_PATH}")
        print(f"   请复制 config_template.json 为 config.json 并填入真实 API key")
        with open(TEMPLATE_CONFIG_PATH, 'r', encoding='utf-8') as f:
            return json.load(f)

    return {}


def load_prompt(course):
    """按课程加载对应 prompt"""
    if course not in COURSE_PROMPTS:
        print(f"❌ 未知课程: {course}")
        print(f"   支持: {', '.join(COURSE_PROMPTS.keys())}")
        sys.exit(1)

    prompt_path = PROMPTS_DIR / COURSE_PROMPTS[course]
    if not prompt_path.exists():
        print(f"❌ 找不到 prompt 文件: {prompt_path}")
        sys.exit(1)

    with open(prompt_path, 'r', encoding='utf-8') as f:
        return f.read()


def call_deepseek_api(text, config):
    """用 curl 调用 DeepSeek API(避免 Python requests 证书问题)"""
    api_host = config.get('api_host', 'https://api.deepseek.com')
    api_key = config.get('api_key', '')
    model = config.get('model', 'deepseek-v4-pro')
    max_tokens = config.get('max_tokens', 384000)

    req_data = {
        'model': model,
        'messages': [{'role': 'user', 'content': text}],
        'max_tokens': max_tokens,
        'temperature': 0.3,
        'stream': False,
    }

    cmd = [
        'curl', '-s', '-X', 'POST', f"{api_host}/chat/completions",
        '-H', f'Authorization: Bearer {api_key}',
        '-H', 'Content-Type: application/json',
        '-d', json.dumps(req_data, ensure_ascii=False),
        '--max-time', '600',
    ]

    result = subprocess.run(cmd, capture_output=True, text=True, timeout=620)
    if result.returncode != 0:
        return None, f"curl error: {result.stderr}"

    try:
        response = json.loads(result.stdout)
        if 'choices' in response and len(response['choices']) > 0:
            return response['choices'][0]['message']['content'], None
        return None, f"API 返回异常: {response.get('error', {}).get('message', result.stdout[:200])}"
    except json.JSONDecodeError as e:
        return None, f"JSON 解析错误: {e}; response: {result.stdout[:200]}"


def extract_seq_from_filename(filename):
    """从文件名前缀提取序号(支持 037 / 001 / 1. 三种格式)"""
    m = re.match(r'^0*(\d+)\.', filename)
    if m:
        return int(m.group(1))
    return None


def process_single_file(txt_path, config, prompt):
    """处理单个 txt 文件"""
    base_name = Path(txt_path).stem
    with open(txt_path, 'r', encoding='utf-8') as f:
        raw_text = f.read()

    print(f"\n[{datetime.now().strftime('%H:%M:%S')}] 处理: {base_name}")
    print(f"  原始长度: {len(raw_text)} 字符")

    request = prompt + "\n\n" + raw_text
    result, err = call_deepseek_api(request, config)

    if err:
        print(f"  ✗ 错误: {err}")
        return False

    delta = (len(result) / max(len(raw_text), 1) - 1) * 100
    print(f"  输出长度: {len(result)} 字符 ({delta:+.1f}%)")

    output_dir = config.get('output_dir', '')
    if output_dir:
        # 如果是按课程自动分子目录
        course = config.get('_course', 'unknown')
        out_path = Path(output_dir) / course / f"{base_name}.md"
        out_path.parent.mkdir(parents=True, exist_ok=True)
        with open(out_path, 'w', encoding='utf-8') as f:
            f.write(result)
        print(f"  ✓ 已保存: {out_path}")
    return True


def list_files(input_dir):
    """列出输入目录中可处理的 .txt 文件"""
    if not Path(input_dir).is_dir():
        return []
    files = sorted([f for f in os.listdir(input_dir) if f.endswith('.txt')])
    return files


def main():
    import argparse
    parser = argparse.ArgumentParser(
        description='张驰老师中医课程讲稿校对(支持三门课程)',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""示例:
  # Dry-run 预览
  %(prog)s --course neijing --start 37 --end 45

  # 实际批量执行
  %(prog)s --course neijing --start 37 --end 45 --batch

  # 单文件
  %(prog)s --course neijing --single "37.《黄帝内经·素问》脉要精微论丙.txt"

  # 列出可处理文件
  %(prog)s --course shanghanlun --list""")

    parser.add_argument('--course', choices=list(COURSE_PROMPTS.keys()),
                        help='课程: shanghanlun / neijing / minglilun')
    parser.add_argument('--single', type=str, default=None, help='处理单个文件')
    parser.add_argument('--batch', action='store_true', help='实际执行(dry-run 默认)')
    parser.add_argument('--start', type=int, default=None, help='起始序号')
    parser.add_argument('--end', type=int, default=None, help='结束序号')
    parser.add_argument('--config', type=str, default=str(DEFAULT_CONFIG_PATH), help='配置文件路径')
    parser.add_argument('--list', action='store_true', help='列出可处理文件')
    args = parser.parse_args()

    # --list 模式:只需课程和输入目录
    if args.list:
        if not args.course:
            print("❌ --list 需要 --course 参数")
            sys.exit(1)
        config = load_config(args.config)
        input_dir = config.get('input_dir', '')
        if not input_dir:
            print("❌ config 中未指定 input_dir")
            sys.exit(1)
        files = list_files(input_dir)
        print(f"输入目录: {input_dir}")
        print(f"课程: {args.course}")
        print(f"可处理文件({len(files)}):")
        for f in files:
            seq = extract_seq_from_filename(f)
            if seq:
                print(f"  [{seq:3d}] {f}")
            else:
                print(f"       {f}")
        return

    # 验证必要参数
    if not args.course:
        print("❌ 必须指定 --course (shanghanlun/neijing/minglilun)")
        sys.exit(1)

    config = load_config(args.config)
    # 把当前课程写到 config,便于子函数读取
    config['_course'] = args.course

    prompt = load_prompt(args.course)

    # 单文件模式
    if args.single:
        # 如果提供了完整路径,直接用;否则在 input_dir 中查找
        if os.path.isabs(args.single) and os.path.exists(args.single):
            target = args.single
        else:
            input_dir = config.get('input_dir', '')
            if not input_dir:
                print("❌ 单文件模式需要在 config 中指定 input_dir,或传入绝对路径")
                sys.exit(1)
            target = os.path.join(input_dir, args.single)
            if not os.path.exists(target):
                print(f"❌ 找不到文件: {target}")
                sys.exit(1)

        process_single_file(target, config, prompt)
        return

    # 批量模式
    input_dir = config.get('input_dir', '')
    if not input_dir or not Path(input_dir).is_dir():
        print(f"❌ 输入目录不存在: {input_dir}")
        print(f"   请在 config.json 中设置正确的 input_dir")
        sys.exit(1)

    files = list_files(input_dir)
    if not files:
        print(f"⚠️  在 {input_dir} 中没有找到 .txt 文件")
        return

    # 过滤序号
    targets = []
    for f in files:
        seq = extract_seq_from_filename(f)
        if seq is None:
            continue
        if args.start is not None and seq < args.start:
            continue
        if args.end is not None and seq > args.end:
            continue
        targets.append((seq, f))

    targets.sort()

    if not targets:
        if args.start is not None or args.end is not None:
            print(f"在 [{args.start}, {args.end or 'MAX'}] 范围内没有匹配的文件")
        else:
            print(f"⚠️  没有可处理的文件")
        return

    # 显示预览
    print(f"课程: {args.course}")
    print(f"准备处理 {len(targets)} 个文件:")
    for seq, f in targets:
        print(f"  [{seq:3d}] {f}")
    print(f"输入目录: {input_dir}")
    print(f"输出目录: {config.get('output_dir', '(未设置)')}")

    if not args.batch:
        print(f"\n(注: 加上 --batch 参数实际执行; 当前仅 dry-run)")
        return

    # 实际批量执行
    print(f"\n{'='*60}")
    print(f"开始批量处理(共 {len(targets)} 篇)")
    print(f"{'='*60}")

    success = 0
    for i, (seq, f) in enumerate(targets, 1):
        print(f"\n=== [{i}/{len(targets)}] ===")
        if process_single_file(os.path.join(input_dir, f), config, prompt):
            success += 1

    print(f"\n{'='*60}")
    print(f"批量完成: {success}/{len(targets)} 成功")
    print(f"输出目录: {config.get('output_dir', '')}/{args.course}/")
    print(f"{'='*60}")


if __name__ == '__main__':
    main()