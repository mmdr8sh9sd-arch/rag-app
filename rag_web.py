import streamlit as st
import os
import dashscope
import chromadb
from pypdf import PdfReader
import requests
import tempfile
import time

# ==================== 配置 ====================
import os

# 尝试从环境变量中读取API Key
DASHSCOPE_API_KEY = os.getenv("DASHSCOPE_API_KEY", "sk-ws-H.EDPPIHX.XfqX.MEYCIQCXCKd9wGx46VvGINsXAJ9iUlatmu9We_atlaE68MYJsAIhAKJ2wwpmww0WqEiu-jVRAwF7TF80Serb4eRqRxwJ8Mma")
dashscope.api_key = DASHSCOPE_API_KEY
PERSIST_DIR = "./chroma_web_db"

# ==================== 核心 RAG 函数（复用之前的逻辑） ====================
def extract_text_from_pdf(pdf_path):
    reader = PdfReader(pdf_path)
    text = ""
    for page in reader.pages:
        text += page.extract_text()
    return text

def split_text(text, chunk_size=500, overlap=50):
    chunks = []
    start = 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        chunks.append(text[start:end])
        start += chunk_size - overlap
    return chunks

def get_embedding(text):
    url = "https://dashscope.aliyuncs.com/api/v1/services/embeddings/text-embedding/text-embedding"
    headers = {
        "Authorization": f"Bearer {DASHSCOPE_API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": "text-embedding-v2",
        "input": {"texts": [text]}
    }
    resp = requests.post(url, headers=headers, json=payload)
    if resp.status_code == 200:
        return resp.json()["output"]["embeddings"][0]["embedding"]
    else:
        raise Exception(f"Embedding失败: {resp.text}")

def create_vector_store(chunks, collection_name="rag_knowledge"):
    client = chromadb.PersistentClient(path=PERSIST_DIR)
    try:
        client.delete_collection(collection_name)
    except:
        pass
    collection = client.create_collection(name=collection_name)
    
    for i, chunk in enumerate(chunks):
        embedding = get_embedding(chunk)
        collection.add(
            documents=[chunk],
            embeddings=[embedding],
            ids=[f"doc_{i}"]
        )
    return collection

def ask_with_rag(question, collection, top_k=3):
    q_embedding = get_embedding(question)
    results = collection.query(query_embeddings=[q_embedding], n_results=top_k)
    retrieved_chunks = results['documents'][0]
    context = "\n\n".join(retrieved_chunks)
    
    messages = [
        {"role": "system", "content": "你是一个知识库助手。请仅根据提供的上下文回答问题。如果上下文中没有相关信息，请直接说'无法回答'，不要编造信息。"},
        {"role": "user", "content": f"上下文：\n{context}\n\n问题：{question}"}
    ]
    
    response = dashscope.Generation.call(
        model='qwen-plus',
        messages=messages,
        result_format='message'
    )
    answer = response.output.choices[0].message.content
    return answer, retrieved_chunks

# ==================== Streamlit UI ====================
def main():
    st.set_page_config(page_title="📚 RAG 知识库问答", layout="wide")
    st.title("📚 智能知识库问答系统 (RAG)")
    st.markdown("上传 PDF 文档，然后基于文档内容提问，系统会给出准确答案并标注来源。")

    # 初始化 session state
    if "collection" not in st.session_state:
        st.session_state.collection = None
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "processed_file" not in st.session_state:
        st.session_state.processed_file = None

    # 侧边栏：文件上传和处理
    with st.sidebar:
        st.header("📤 上传文档")
        uploaded_file = st.file_uploader("选择 PDF 文件", type="pdf")
        
        if uploaded_file is not None:
            # 检查是否已经处理过相同文件
            if st.session_state.processed_file != uploaded_file.name:
                with st.spinner("正在处理 PDF，请稍候..."):
                    # 保存临时文件
                    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
                        tmp.write(uploaded_file.getvalue())
                        tmp_path = tmp.name
                    
                    # 提取文本
                    raw_text = extract_text_from_pdf(tmp_path)
                    chunks = split_text(raw_text)
                    st.info(f"✂️ PDF 已切分为 {len(chunks)} 个文档块")
                    
                    # 创建向量库
                    collection = create_vector_store(chunks)
                    st.session_state.collection = collection
                    st.session_state.processed_file = uploaded_file.name
                    # 清空旧的对话记录
                    st.session_state.messages = []
                    
                    # 删除临时文件
                    os.unlink(tmp_path)
                    
                    st.success("✅ 文档处理完成！现在可以开始提问了。")
            else:
                st.success(f"📄 当前知识库：{uploaded_file.name}")
        
        # 显示当前状态
        if st.session_state.collection is not None:
            st.info("📚 知识库已加载，可开始提问")
        else:
            st.warning("⚠️ 请上传 PDF 文件以构建知识库")

        # 重置按钮
        if st.button("🗑️ 清空知识库"):
            st.session_state.collection = None
            st.session_state.processed_file = None
            st.session_state.messages = []
            # 删除持久化目录
            import shutil
            if os.path.exists(PERSIST_DIR):
                shutil.rmtree(PERSIST_DIR)
            st.success("已清空知识库")

    # 主界面：聊天区域
    # 显示历史消息
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if "sources" in msg and msg["sources"]:
                with st.expander("📎 参考来源"):
                    for i, src in enumerate(msg["sources"], 1):
                        st.write(f"**片段 {i}:** {src[:200]}...")

    # 输入框
    if prompt := st.chat_input("请输入你的问题"):
        # 检查是否有知识库
        if st.session_state.collection is None:
            st.warning("请先上传 PDF 文档并完成处理。")
            st.stop()
        
        # 显示用户消息
        with st.chat_message("user"):
            st.markdown(prompt)
        st.session_state.messages.append({"role": "user", "content": prompt})
        
        # 调用 RAG
        with st.chat_message("assistant"):
            with st.spinner("思考中..."):
                try:
                    answer, sources = ask_with_rag(prompt, st.session_state.collection)
                    st.markdown(answer)
                    # 显示来源
                    if sources:
                        with st.expander("📎 参考来源"):
                            for i, src in enumerate(sources, 1):
                                st.write(f"**片段 {i}:** {src[:200]}...")
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": answer,
                        "sources": sources
                    })
                except Exception as e:
                    st.error(f"发生错误：{str(e)}")

if __name__ == "__main__":
    main()