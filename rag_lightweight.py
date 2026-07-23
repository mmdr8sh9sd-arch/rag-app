import os
import dashscope
import chromadb
from pypdf import PdfReader
import requests

# ==================== 配置 ====================
DASHSCOPE_API_KEY = "sk-ws-H.EDPPIHX.XfqX.MEYCIQCXCKd9wGx46VvGINsXAJ9iUlatmu9We_atlaE68MYJsAIhAKJ2wwpmww0WqEiu-jVRAwF7TF80Serb4eRqRxwJ8Mma"  # 替换为你的百炼Key
dashscope.api_key = DASHSCOPE_API_KEY

# ==================== 1. 读取PDF ====================
def extract_text_from_pdf(pdf_path):
    reader = PdfReader(pdf_path)
    text = ""
    for page in reader.pages:
        text += page.extract_text()
    return text

# ==================== 2. 切分文本 ====================
def split_text(text, chunk_size=500, overlap=50):
    chunks = []
    start = 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        chunks.append(text[start:end])
        start += chunk_size - overlap
    return chunks

# ==================== 3. 调用 DashScope Embedding ====================
def get_embedding(text):
    """调用百炼的 text-embedding-v2 模型"""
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

# ==================== 4. 创建向量库 ====================
def create_vector_store(chunks, collection_name="rag_knowledge"):
    client = chromadb.PersistentClient(path="./chroma_lightweight")
    # 删除旧collection（如果存在）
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
    print(f"✅ 已存储 {len(chunks)} 个文档块")
    return collection

# ==================== 5. 检索 + 生成 ====================
def ask_with_rag(question, collection, top_k=3):
    # 5a. 将问题向量化
    q_embedding = get_embedding(question)
    
    # 5b. 检索相似文档块
    results = collection.query(query_embeddings=[q_embedding], n_results=top_k)
    retrieved_chunks = results['documents'][0]
    
    # 5c. 构建上下文
    context = "\n\n".join(retrieved_chunks)
    
    # 5d. 调用大模型生成答案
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

# ==================== 6. 主程序 ====================
def main():
    print("=" * 50)
    print("📚 轻量级 RAG 知识库 (基于 PDF)")
    print("=" * 50)
    
    pdf_path = input("请输入 PDF 文件路径: ").strip()
    if not os.path.exists(pdf_path):
        print("❌ 文件不存在")
        return
    
    # 读取并切分
    raw_text = extract_text_from_pdf(pdf_path)
    chunks = split_text(raw_text)
    print(f"✂️ 已切分为 {len(chunks)} 个文档块")
    
    # 向量化并存储
    collection = create_vector_store(chunks)
    
    print("\n🤖 问答已就绪 (输入 'exit' 退出)")
    while True:
        q = input("\n👤 你: ")
        if q.lower() == 'exit':
            break
        answer, sources = ask_with_rag(q, collection)
        print(f"\n🤖 {answer}")
        print("\n📎 参考片段：")
        for i, src in enumerate(sources, 1):
            print(f"   [{i}] {src[:100]}...")

if __name__ == "__main__":
    main()