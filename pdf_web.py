#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PDF 转 TXT/MD 在线工具
Streamlit Web 版本 - 可通过公网访问
"""

import fitz  # pymupdf
import streamlit as st
import zipfile
import io
import tempfile
from pathlib import Path
from datetime import datetime

st.set_page_config(
    page_title="PDF 转换工具",
    page_icon="📄",
    layout="wide"
)

st.title("📄 PDF 转换工具")
st.markdown("拖拽 PDF 文件，一键转换为 TXT 或 Markdown 格式")

# 侧边栏设置
st.sidebar.header("设置")
output_format = st.sidebar.radio(
    "输出格式",
    ["TXT", "Markdown"],
    index=0
)

st.sidebar.markdown("---")
st.sidebar.info("""
**使用说明**
1. 拖拽 PDF 文件到上传区
2. 选择输出格式
3. 点击"开始转换"
4. 下载转换后的文件

**隐私说明**
文件仅在服务器临时处理，完成后自动删除
""")

# 文件上传区
uploaded_files = st.file_uploader(
    "选择 PDF 文件（支持多选）",
    type=["pdf"],
    accept_multiple_files=True,
    help="可以直接拖拽文件到这里"
)

# 转换函数
def pdf_to_text(pdf_bytes):
    """PDF 转 TXT"""
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    text_content = ""
    
    for i, page in enumerate(doc):
        text = page.get_text()
        if text.strip():
            text_content += f"\n{'='*50}\n"
            text_content += f"第 {i+1} 页\n"
            text_content += f"{'='*50}\n\n"
            text_content += text + "\n"
    
    doc.close()
    return text_content

def pdf_to_markdown(pdf_bytes, filename):
    """PDF 转 Markdown"""
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    md_content = f"# {filename}\n\n"
    md_content += f"*转换时间：{datetime.now().strftime('%Y-%m-%d %H:%M')}*\n\n---\n\n"
    
    for i, page in enumerate(doc):
        text = page.get_text()
        if text.strip():
            md_content += f"## 第 {i+1} 页\n\n"
            md_content += text + "\n\n"
    
    doc.close()
    return md_content

# 转换按钮和进度
if uploaded_files:
    st.write(f"📚 已选择 **{len(uploaded_files)}** 个文件")
    
    col1, col2 = st.columns([3, 1])
    with col1:
        convert_btn = st.button("🚀 开始转换", type="primary", use_container_width=True)
    
    if convert_btn:
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        converted_files = []
        success_count = 0
        failed_count = 0
        
        for i, uploaded_file in enumerate(uploaded_files):
            status_text.text(f"正在转换：{uploaded_file.name} ({i+1}/{len(uploaded_files)})")
            
            try:
                pdf_bytes = uploaded_file.read()
                filename = Path(uploaded_file.name).stem
                
                if output_format == "TXT":
                    content = pdf_to_text(pdf_bytes)
                    ext = "txt"
                else:
                    content = pdf_to_markdown(pdf_bytes, filename)
                    ext = "md"
                
                converted_files.append({
                    "name": f"{filename}.{ext}",
                    "content": content,
                    "original": uploaded_file.name
                })
                success_count += 1
                
            except Exception as e:
                st.error(f"❌ {uploaded_file.name} 转换失败：{str(e)}")
                failed_count += 1
            
            progress_bar.progress((i + 1) / len(uploaded_files))
        
        status_text.text(f"✅ 转换完成：成功 {success_count} 个，失败 {failed_count} 个")
        
        # 下载区
        st.markdown("---")
        st.subheader("📥 下载结果")
        
        if converted_files:
            # 单个下载
            cols = st.columns(min(len(converted_files), 3))
            for idx, file_info in enumerate(converted_files):
                with cols[idx % 3]:
                    st.download_button(
                        label=f"📄 下载 {file_info['name']}",
                        data=file_info['content'],
                        file_name=file_info['name'],
                        mime="text/plain",
                        use_container_width=True
                    )
            
            # 打包下载
            if len(converted_files) > 1:
                st.markdown("### 或打包下载全部")
                
                zip_buffer = io.BytesIO()
                with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zip_file:
                    for file_info in converted_files:
                        zip_file.writestr(file_info['name'], file_info['content'])
                
                zip_name = f"pdf_convert_{datetime.now().strftime('%Y%m%d_%H%M')}.zip"
                st.download_button(
                    label=f"📦 下载全部 ({len(converted_files)}个文件)",
                    data=zip_buffer.getvalue(),
                    file_name=zip_name,
                    mime="application/zip",
                    use_container_width=True
                )
        
        # 重置按钮
        if st.button("🔄 转换其他文件"):
            st.rerun()

else:
    st.info("👆 请在上方选择 PDF 文件")
    st.markdown("""
    ### 💡 使用提示
    - 支持批量上传多个 PDF 文件
    - 转换后的文件可直接下载或打包下载
    - 如有问题，请检查 PDF 是否损坏或加密
    """)

# 页脚
st.markdown("---")
st.caption(f"PDF 转换工具 v1.0 | 当前格式：{output_format}")