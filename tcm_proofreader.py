#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
中医讲稿校对工具 - 伤寒明理论
将课堂语音转写SRT字幕文件转换为整理后的逐字讲稿。
使用DeepSeek API进行智能校对，遵循特定的整理规则。
"""

import os, re, json, requests, time, sys, argparse, warnings
from datetime import datetime
from requests.packages.urllib3.exceptions import InsecureRequestWarning

# 禁用SSL警告（针对某些网络环境）
warnings.simplefilter('ignore', InsecureRequestWarning)

def srt_to_text(srt_path):
    """
    将SRT字幕文件转换为纯文本。
    
    参数:
        srt_path (str): SRT文件路径
    
    返回:
        str: 提取的纯文本内容
    """
    with open(srt_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    blocks = content.strip().split('\n\n')
    text_lines = []
    for block in blocks:
        lines = block.strip().split('\n')
        if len(lines) >= 3:
            text_lines.extend(lines[2:])
        elif len(lines) == 2:
            text_lines.append(lines[1])
    
    text = ' '.join([line.strip() for line in text_lines if line.strip()])
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def load_prompt(prompt_path):
    """
    加载校对提示词。
    
    参数:
        prompt_path (str): 提示词文件路径
    
    返回:
        str: 提示词内容
    """
    with open(prompt_path, 'r', encoding='utf-8') as f:
        return f.read()

def load_config(config_path):
    """
    加载配置文件。
    
    参数:
        config_path (str): 配置文件路径
    
    返回:
        dict: 配置字典
    """
    if not os.path.exists(config_path):
        raise FileNotFoundError(f"配置文件不存在: {config_path}")
    
    with open(config_path, 'r') as f:
        config = json.load(f)
    
    required_keys = ['api_host', 'api_key', 'model']
    for key in required_keys:
        if key not in config:
            raise ValueError(f"配置文件缺少必要字段: {key}")
    
    return config

def proofread_text(text, system_prompt, api_host, api_key, model, max_retries=3):
    """
    调用DeepSeek API进行文本校对。
    
    参数:
        text (str): 待校对的文本
        system_prompt (str): 系统提示词
        api_host (str): API端点
        api_key (str): API密钥
        model (str): 模型名称
        max_retries (int): 最大重试次数
    
    返回:
        str: 校对后的文本
    """
    url = f"{api_host}/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": text}
    ]
    
    data = {
        "model": model,
        "messages": messages,
        "temperature": 0.7,
        "max_tokens": 12000,  # DeepSeek V4-Pro支持最大384K输出，这里保守设置
        "stream": False
    }
    
    for attempt in range(max_retries):
        try:
            print(f"  API调用尝试 {attempt + 1}/{max_retries}...")
            response = requests.post(url, headers=headers, json=data, timeout=600, verify=False)
            response.raise_for_status()
            result = response.json()
            
            if 'choices' in result and len(result['choices']) > 0:
                return result['choices'][0]['message']['content']
            else:
                return "错误：未返回有效内容"
        except requests.exceptions.RequestException as e:
            print(f"  请求错误: {str(e)}")
            if attempt < max_retries - 1:
                time.sleep(5)
            else:
                return f"请求错误(多次重试后失败): {str(e)}"
        except json.JSONDecodeError as e:
            return f"JSON解析错误: {str(e)}"
    
    return "未知错误"

def process_single_file(srt_path, prompt_path, config_path, output_dir=None):
    """
    处理单个SRT文件。
    
    参数:
        srt_path (str): SRT文件路径
        prompt_path (str): 提示词文件路径
        config_path (str): 配置文件路径
        output_dir (str, optional): 输出目录，默认为同目录下的"整理后"文件夹
    
    返回:
        dict: 处理结果信息
    """
    # 加载配置和提示词
    config = load_config(config_path)
    system_prompt = load_prompt(prompt_path)
    
    # 设置输出目录
    if output_dir is None:
        output_dir = os.path.join(os.path.dirname(srt_path), "整理后")
    os.makedirs(output_dir, exist_ok=True)
    
    base_name = os.path.splitext(os.path.basename(srt_path))[0]
    print(f"[{datetime.now().strftime('%H:%M:%S')}] 开始处理: {base_name}")
    
    # 转换SRT到TXT
    print(f"  步骤1: 转换SRT到TXT...")
    text = srt_to_text(srt_path)
    print(f"  提取文本长度: {len(text)} 字符")
    
    # 保存TXT文件（可选）
    txt_dir = os.path.join(os.path.dirname(srt_path), "转写稿")
    os.makedirs(txt_dir, exist_ok=True)
    txt_file = os.path.join(txt_dir, f"{base_name}.txt")
    with open(txt_file, 'w', encoding='utf-8') as f:
        f.write(text)
    print(f"  TXT已保存: {txt_file}")
    
    # 校对
    print(f"  步骤2: 调用API校对...")
    start_time = time.time()
    proofread_result = proofread_text(
        text, system_prompt,
        config['api_host'], config['api_key'], config['model']
    )
    elapsed = time.time() - start_time
    print(f"  校对完成，耗时 {elapsed:.1f} 秒，结果长度: {len(proofread_result)} 字符")
    
    # 保存校对结果
    output_file = os.path.join(output_dir, f"{base_name}.md")
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(proofread_result)
    print(f"  整理后已保存: {output_file}")
    
    return {
        "base_name": base_name,
        "srt_file": srt_path,
        "txt_file": txt_file,
        "output_file": output_file,
        "text_len": len(text),
        "result_len": len(proofread_result),
        "elapsed": elapsed
    }

def process_batch(input_dir, prompt_path, config_path, output_dir=None):
    """
    批量处理目录中的所有SRT文件。
    
    参数:
        input_dir (str): 包含SRT文件的输入目录
        prompt_path (str): 提示词文件路径
        config_path (str): 配置文件路径
        output_dir (str, optional): 输出目录，默认为输入目录下的"整理后"文件夹
    
    返回:
        list: 所有处理结果
    """
    if not os.path.isdir(input_dir):
        raise NotADirectoryError(f"输入目录不存在: {input_dir}")
    
    # 收集所有SRT文件
    srt_files = []
    for file in os.listdir(input_dir):
        if file.lower().endswith('.srt'):
            srt_files.append(os.path.join(input_dir, file))
    
    srt_files.sort()
    if not srt_files:
        print(f"警告: 在目录 {input_dir} 中未找到SRT文件")
        return []
    
    print(f"找到 {len(srt_files)} 个SRT文件:")
    for i, f in enumerate(srt_files, 1):
        print(f"  {i}. {os.path.basename(f)}")
    
    # 设置输出目录
    if output_dir is None:
        output_dir = os.path.join(input_dir, "整理后")
    os.makedirs(output_dir, exist_ok=True)
    
    # 开始批量处理
    results = []
    total_start = time.time()
    
    for i, srt_file in enumerate(srt_files, 1):
        print(f"\n{'='*60}")
        print(f"处理进度 [{i}/{len(srt_files)}]: {os.path.basename(srt_file)}")
        print(f"{'='*60}")
        
        result = process_single_file(srt_file, prompt_path, config_path, output_dir)
        results.append(result)
        
        # 显示当前统计
        print(f"\n当前统计:")
        print(f"  已处理: {len(results)} 个文件")
        print(f"  总耗时: {(time.time() - total_start)/60:.1f} 分钟")
        
        # 文件间短暂休息
        if i < len(srt_files):
            time.sleep(2)
    
    # 最终统计
    total_time = time.time() - total_start
    print(f"\n{'='*60}")
    print(f"批量处理完成！")
    print(f"{'='*60}")
    print(f"总文件数: {len(srt_files)}")
    print(f"总耗时: {total_time/60:.1f} 分钟")
    
    # 保存处理记录
    log_file = os.path.join(output_dir, f"processing_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
    with open(log_file, 'w', encoding='utf-8') as f:
        json.dump({
            "timestamp": datetime.now().isoformat(),
            "total_files": len(srt_files),
            "total_time_seconds": total_time,
            "results": results
        }, f, ensure_ascii=False, indent=2)
    print(f"\n处理日志已保存: {log_file}")
    
    return results

def main():
    """命令行主函数"""
    parser = argparse.ArgumentParser(
        description="中医讲稿校对工具 - 将SRT字幕转换为整理后的逐字讲稿",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 处理单个文件
  python tcm_proofreader.py example.srt -p prompt_minglilun.txt -c config.json
  
  # 批量处理目录
  python tcm_proofreader.py ./srt_files/ -p prompt_minglilun.txt -c config.json -o ./output/
  
  # 使用默认配置文件（config.json）
  python tcm_proofreader.py example.srt -p prompt_minglilun.txt
        """
    )
    
    parser.add_argument(
        "input",
        help="SRT文件路径或包含SRT文件的目录"
    )
    parser.add_argument(
        "-p", "--prompt",
        default="prompt_minglilun.txt",
        help="提示词文件路径 (默认: prompt_minglilun.txt)"
    )
    parser.add_argument(
        "-c", "--config",
        default="config.json",
        help="配置文件路径 (默认: config.json)"
    )
    parser.add_argument(
        "-o", "--output",
        help="输出目录 (默认: 输入目录下的'整理后'文件夹)"
    )
    
    args = parser.parse_args()
    
    try:
        # 检查输入类型
        if os.path.isfile(args.input):
            # 单个文件处理
            if not args.input.lower().endswith('.srt'):
                print(f"警告: 输入文件可能不是SRT格式: {args.input}")
            
            result = process_single_file(args.input, args.prompt, args.config, args.output)
            print(f"\n处理完成: {result['base_name']}")
            
        elif os.path.isdir(args.input):
            # 批量处理
            results = process_batch(args.input, args.prompt, args.config, args.output)
            if results:
                print(f"\n成功处理 {len(results)} 个文件")
            else:
                print("未处理任何文件")
                
        else:
            print(f"错误: 输入路径不存在: {args.input}")
            sys.exit(1)
            
    except Exception as e:
        print(f"错误: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()