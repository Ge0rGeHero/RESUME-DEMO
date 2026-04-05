import os
import json
import hashlib
from uuid import UUID
from glob import glob
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct

# ================= 配置区域 =================
DATA_FOLDER = "./output_data"      # 存放 JSON 文件的文件夹路径
DB_PATH = "./rag_database"         # 数据库本地存储路径
COLLECTION_NAME = "job_positions"   # 集合（表）名称
BATCH_SIZE = 50                    # 每批次提交的数据量
# ===========================================

def generate_consistent_uuid(input_str):
    """
    将你的 12 位随机哈希 ID 转换为 Qdrant 要求的标准 UUID 格式。
    相同的输入永远对应相同的 UUID。
    """
    hash_digest = hashlib.md5(input_str.encode('utf-8')).hexdigest()
    return str(UUID(hex=hash_digest))

def main():
    # 1. 初始化客户端（本地持久化模式）
    client = QdrantClient(path=DB_PATH)
    
    # 2. 扫描文件夹下的所有 JSON
    file_paths = glob(os.path.join(DATA_FOLDER, "*.json"))
    if not file_paths:
        print(f"❌ 错误：在 {DATA_FOLDER} 中没找到 JSON 文件，请检查路径。")
        return
    print(f"📂 扫描到 {len(file_paths)} 个文件，准备开始导入...")

    # 3. 读取第一个文件获取 Embedding 维度
    try:
        with open(file_paths[0], 'r', encoding='utf-8') as f:
            sample = json.load(f)
            vector_dim = len(sample["embedding"])
            print(f"🔍 自动检测到向量维度为: {vector_dim}")
    except Exception as e:
        print(f"❌ 读取示例文件失败: {e}")
        return

    # 4. 初始化集合 (每次运行都会清空并重建，确保数据一致)
    print(f"🔨 正在初始化集合: {COLLECTION_NAME}...")
    client.recreate_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=VectorParams(size=vector_dim, distance=Distance.COSINE),
    )

    # 5. 循环解析并批量上传
    points = []
    success_count = 0

    for i, path in enumerate(file_paths):
        try:
            with open(path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                
                # 获取并转换 ID
                raw_id = data.get("id")
                if not raw_id:
                    continue
                qdrant_id = generate_consistent_uuid(raw_id)

                # 提取元数据 (Payload)
                payload = {
                    "original_id": raw_id,
                    "job_title": data.get("job_title", ""),
                    "city": data.get("city", ""),
                    "salary": data.get("salary_range", ""),
                    "hard_skills": data.get("hard_skills", []),
                    "soft_skills": data.get("soft_skills", []),
                    "experience": data.get("experience_years", ""),
                    "education": data.get("education", ""),
                    "raw_text": data.get("raw_jd_text", "")
                }

                # 构建 Point 结构
                point = PointStruct(
                    id=qdrant_id,
                    vector=data["embedding"],
                    payload=payload
                )
                points.append(point)

                # 达到批次大小后执行上传
                if len(points) >= BATCH_SIZE:
                    client.upsert(collection_name=COLLECTION_NAME, points=points)
                    success_count += len(points)
                    print(f"🚀 已导入 {success_count} 条...")
                    points = []

        except Exception as e:
            print(f"⚠️ 跳过文件 {path}: {e}")

    # 上传最后一批剩余数据
    if points:
        client.upsert(collection_name=COLLECTION_NAME, points=points)
        success_count += len(points)

    print(f"\n✅ 导入成功！共计 {success_count} 个岗位进入数据库。")
    print(f"💾 数据库文件存放在: {os.path.abspath(DB_PATH)}")

if __name__ == "__main__":
    main()
