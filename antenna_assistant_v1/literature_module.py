import os
import fitz  # PyMuPDF
from openai import OpenAI

# 初始化 OpenAI 客户端（使用 Manus 预配置的环境变量）
client = OpenAI()

def extract_text_from_pdf(file_path, max_pages=5):
    """
    从 PDF 中提取前几页的文本内容
    """
    text = ""
    try:
        doc = fitz.open(file_path)
        for i in range(min(len(doc), max_pages)):
            text += doc[i].get_text()
        doc.close()
    except Exception as e:
        print(f"解析 PDF 出错: {e}")
    return text

def process_literature_web(file_path):
    """
    Web 版本的文献处理函数，使用 AI 提取真实信息
    """
    # 1. 提取文本
    pdf_text = extract_text_from_pdf(file_path)
    
    if not pdf_text.strip():
        return {
            'table': "| 错误 | 无法从 PDF 中提取文本内容 |",
            'keywords': "解析失败",
            'markdown': "解析失败"
        }

    # 2. 调用 AI 进行结构化提取
    prompt = f"""
    你是一个专业的天线与微波射频领域科研助手。请阅读以下论文片段，并按照要求提取信息。
    
    论文内容：
    {pdf_text[:4000]}  # 限制长度以防超出 token
    
    请提取以下四项信息，并以 Markdown 表格形式输出：
    1. 研究问题与创新：研究背景、核心痛点及创新方案。
    2. 天线结构与方法：天线类型、介质材料、仿真工具(如CST/HFSS)。
    3. 关键性能参数：频率、带宽(S11<-10dB)、增益、效率、尺寸。若原文缺失则标注“未提及”。
    4. 结论与应用：主要结论与实际应用领域。
    
    最后提供 3-5 个专业关键词。
    
    输出格式要求：
    表格：
    | 提取维度 | 详细内容 |
    | :--- | :--- |
    | **研究问题与创新** | ... |
    | **天线结构与方法** | ... |
    | **关键性能参数** | ... |
    | **结论与应用** | ... |
    
    关键词：#关键词1 #关键词2 ...
    """

    try:
        response = client.chat.completions.create(
            model="gpt-4.1-mini",
            messages=[
                {"role": "system", "content": "你是一个专业的天线科研助手。"},
                {"role": "user", "content": prompt}
            ]
        )
        
        full_response = response.choices[0].message.content
        
        # 解析 AI 返回的内容
        if "表格：" in full_response:
            parts = full_response.split("表格：")
            content = parts[1] if len(parts) > 1 else full_response
        else:
            content = full_response
            
        # 提取表格和关键词
        table_lines = []
        keywords = ""
        for line in content.split('\n'):
            if '|' in line:
                table_lines.append(line)
            if '关键词：' in line or 'Keywords:' in line:
                keywords = line.replace('关键词：', '').replace('Keywords:', '').strip()
        
        table = '\n'.join(table_lines)
        
        markdown = f"""# 文献分析报告

## 提取结果

{table}

## 归档标签

关键词：{keywords}
"""
        
        return {
            'table': table,
            'keywords': keywords,
            'markdown': markdown
        }
        
    except Exception as e:
        return {
            'table': f"| 错误 | AI 提取失败: {str(e)} |",
            'keywords': "提取失败",
            'markdown': f"提取失败: {str(e)}"
        }

def process_literature(file_path):
    """
    命令行版本的文献处理函数
    """
    print("--- 模块一：文献速读与整理 ---")
    result = process_literature_web(file_path)
    print(result['table'])
    print(f"\n关键词：{result['keywords']}")
    print("\n--- 处理完成 ---")
