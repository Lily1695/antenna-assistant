import streamlit as st
import os
import sys
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from io import StringIO
import tempfile

# 设置页面配置
st.set_page_config(
    page_title="天线科研双核助手",
    page_icon="📡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 自定义样式
st.markdown("""
<style>
    .title-main {
        text-align: center;
        color: #1f77b4;
        font-size: 2.5em;
        font-weight: bold;
        margin-bottom: 10px;
    }
    .subtitle {
        text-align: center;
        color: #666;
        font-size: 1.1em;
        margin-bottom: 30px;
    }
    .module-box {
        padding: 15px;
        border-radius: 8px;
        background-color: #f0f2f6;
        margin: 10px 0;
    }
</style>
""", unsafe_allow_html=True)

# 标题
st.markdown('<div class="title-main">📡 天线科研双核助手</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">智能文献整理 × 实验数据分析</div>', unsafe_allow_html=True)

# 侧边栏说明
with st.sidebar:
    st.header("📖 使用指南")
    st.markdown("""
    **功能特性：**
    
    1️⃣ **文献速读** (PDF)
    - 自动提取研究创新点
    - 结构化整理关键参数
    - 生成专业标签
    
    2️⃣ **实验报告** (数据)
    - 支持 .s1p, .s2p, .csv
    - 自动计算带宽与谐振频率
    - 生成学术级图表
    
    **操作步骤：**
    1. 选择处理模块
    2. 上传对应文件
    3. 点击"开始分析"
    4. 下载结果
    """)

# 主界面
tab1, tab2 = st.tabs(["📄 文献速读与整理", "📊 实验报告生成"])

with tab1:
    st.markdown('<div class="module-box"><b>模块一：文献速读与整理</b><br>上传 PDF 文献，自动提取研究创新、天线结构、关键参数及应用</div>', unsafe_allow_html=True)
    
    pdf_file = st.file_uploader("上传 PDF 文献", type=["pdf"], key="pdf_upload")
    
    if pdf_file is not None:
        st.info(f"✅ 检测到 PDF 文件，即将执行【文献速读与整理】流程，请确认。")
        
        if st.button("开始分析 (文献)", key="btn_literature"):
            with st.spinner("正在分析文献..."):
                # 保存临时文件
                with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
                    tmp.write(pdf_file.getbuffer())
                    tmp_path = tmp.name
                
                try:
                    # 调用文献处理模块
                    from literature_module import process_literature_web
                    result = process_literature_web(tmp_path)
                    
                    st.success("✅ 分析完成！")
                    
                    # 显示结果表格
                    st.subheader("📋 提取结果")
                    st.markdown(result['table'])
                    
                    # 显示标签
                    st.subheader("🏷️ 归档标签")
                    st.markdown(f"**关键词：** {result['keywords']}")
                    
                    # 下载选项
                    st.download_button(
                        label="下载 Markdown 报告",
                        data=result['markdown'],
                        file_name="literature_analysis.md",
                        mime="text/markdown"
                    )
                    
                finally:
                    os.unlink(tmp_path)

with tab2:
    st.markdown('<div class="module-box"><b>模块二：实验报告生成</b><br>上传 .s1p, .s2p 或 .csv 数据文件，自动计算性能参数并生成图表</div>', unsafe_allow_html=True)
    
    data_file = st.file_uploader("上传实验数据文件", type=["s1p", "s2p", "csv"], key="data_upload")
    
    if data_file is not None:
        file_ext = os.path.splitext(data_file.name)[1].upper()
        st.info(f"✅ 检测到 {file_ext} 文件，即将执行【实验报告生成】流程，请确认。")
        
        if st.button("开始分析 (数据)", key="btn_data"):
            with st.spinner("正在处理数据..."):
                # 保存临时文件
                with tempfile.NamedTemporaryFile(suffix=os.path.splitext(data_file.name)[1], delete=False) as tmp:
                    tmp.write(data_file.getbuffer())
                    tmp_path = tmp.name
                
                try:
                    # 调用数据处理模块
                    from data_module import process_data_web
                    result = process_data_web(tmp_path)
                    
                    if result['success']:
                        st.success("✅ 分析完成！")
                        
                        # 显示关键参数
                        st.subheader("📊 分析结果")
                        col1, col2, col3 = st.columns(3)
                        
                        with col1:
                            st.metric("中心谐振频率", result['f_center'], result['f_center_unit'])
                        with col2:
                            st.metric("S11 最小值", result['s11_min'], "dB")
                        with col3:
                            st.metric("阻抗带宽", result['bandwidth'], result['bw_unit'])
                        
                        # 显示图表
                        st.subheader("📈 S11 曲线图")
                        st.pyplot(result['figure'])
                        
                        # 下载选项
                        st.download_button(
                            label="下载分析图表 (PNG)",
                            data=result['plot_bytes'],
                            file_name="s11_analysis.png",
                            mime="image/png"
                        )
                        
                        st.download_button(
                            label="下载分析报告 (Markdown)",
                            data=result['markdown'],
                            file_name="data_analysis.md",
                            mime="text/markdown"
                        )
                    else:
                        st.error(f"❌ 分析失败：{result['error']}")
                        
                finally:
                    os.unlink(tmp_path)

# 页脚
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #999; font-size: 0.9em;">
    <p>天线科研双核助手 v1.0 | 为天线与微波射频研究者设计</p>
</div>
""", unsafe_allow_html=True)
