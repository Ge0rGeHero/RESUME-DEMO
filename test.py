import os
from qdrant_client import QdrantClient
from sentence_transformers import SentenceTransformer

# ================= 配置区域 =================
DB_PATH = "./rag_database"
COLLECTION_NAME = "job_positions"
MODEL_NAME = "BAAI/bge-small-zh-v1.5"
# ===========================================

# 初始化模型
print(f"📦 正在加载模型: {MODEL_NAME}...")
model = SentenceTransformer(MODEL_NAME)

def search_jobs(query_text, top_k=3):
    # 显式初始化本地存储客户端
    client = QdrantClient(path=DB_PATH)
    
    # 生成向量
    query_vector = model.encode(query_text, normalize_embeddings=True).tolist()
    
    print(f"\n🔎 检索词: '{query_text}'")
    
    try:
        # 使用更通用的方法进行检索
        # 如果 client.search 报错，尝试 client.query_points (新版推荐)
        if hasattr(client, 'search'):
            results = client.search(
                collection_name=COLLECTION_NAME,
                query_vector=query_vector,
                limit=top_k,
                with_payload=True
            )
        else:
            # 适配极新或特定版本的 API
            results = client.query_points(
                collection_name=COLLECTION_NAME,
                query=query_vector,
                limit=top_k
            ).points

        if not results:
            print("❌ 未找到匹配结果")
            return

        print(f"✅ 找到 {len(results)} 个匹配岗位：\n" + "-"*30)
        for i, res in enumerate(results):
            p = res.payload
            print(f"[{i+1}] {p.get('job_title')} | {p.get('city')} | 得分: {res.score:.4f}")
            print(f"   技能: {', '.join(p.get('hard_skills', []))}")
            
    except Exception as e:
        print(f"❌ 检索时发生意外错误: {e}")
        print("💡 建议尝试运行: pip install --upgrade qdrant-client")

if __name__ == "__main__":
    # 快速测试
    test_query = input("请输入搜索词: ")
    search_jobs(test_query)
