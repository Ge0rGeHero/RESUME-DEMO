import os
from qdrant_client import QdrantClient
from sentence_transformers import SentenceTransformer

# ================= 配置区域 =================
DB_PATH = "./rag_database"  # 数据库路径
COLLECTION_NAME = "job_positions"  # 集合名称
MODEL_NAME = "BAAI/bge-small-zh-v1.5"  # 你的模型名称
# ===========================================

# 1. 加载模型（第一次运行会自动下载，后续使用缓存）
print(f"Loading embedding model: {MODEL_NAME}...")
model = SentenceTransformer(MODEL_NAME)


def get_text_embedding(text):
    """使用 BGE 模型生成查询向量"""
    # BGE 模型在检索时，建议给查询文本加上指令前缀（特别是 v1.5 版本）
    # 但如果是简单的相似度比对，直接 encode 即可
    embedding = model.encode(text, normalize_embeddings=True)
    return embedding.tolist()


def search_jobs(query_text, top_k=3):
    # 初始化客户端
    client = QdrantClient(path=DB_PATH)

    # 将搜索词转为向量
    query_vector = get_text_embedding(query_text)

    print(f"\n🔎 正在为您检索: '{query_text}'")
    print(f"🚀 匹配结果如下：\n" + "=" * 50)

    # 执行检索
    search_results = client.query_points(
        collection_name=COLLECTION_NAME,
        query=query_vector,
        limit=top_k,
        with_payload=True,
    )

    if not search_results.points:
        print("😅 库里好像没有类似的岗位信息。")
        return

    for i, res in enumerate(search_results.points):
        p = res.payload if res.payload else {}
        score = res.score

        print(f"【排名 No.{i + 1}】 匹配得分: {score:.4f}")
        print(f"🏢 岗位: {p.get('job_title')} | {p.get('city')}")
        print(f"💰 薪资: {p.get('salary')} | 经验: {p.get('experience')}")
        print(f"🛠️ 技能需求: {', '.join(p.get('hard_skills', []))}")

        # 打印一段 JD 摘要预览
        content = p.get("raw_text", "")
        summary = (content[:100] + "...") if len(content) > 100 else content
        print(f"📝 简述: {summary}")
        print("-" * 50)


if __name__ == "__main__":
    while True:
        user_query = input("\n请输入搜索关键词 (输入 'q' 退出): ")
        if user_query.lower() == "q":
            break
        search_jobs(user_query)
