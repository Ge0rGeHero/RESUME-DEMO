import os
import json
import glob
import hashlib
from openai import OpenAI
from sentence_transformers import SentenceTransformer
from dotenv import load_dotenv

# 这行代码会自动寻找同级目录下的 .env 文件，并将其载入系统环境变量
load_dotenv()

# 优雅地解决 HuggingFace 模型下载网络问题
os.environ["HF_ENDPOINT"] = "https://hf-mirror.com"

# ==================== 配置区 ====================
# 初始化 OpenAI 客户端（根据你的实际 API 补充）
client = OpenAI(
    api_key=os.getenv("ARK_API_KEY"),
    base_url="https://ark.cn-beijing.volces.com/api/coding/v3",
)

# 初始化本地向量化模型（BGE 在中文 RAG 任务中非常强悍，且小巧）
print("正在加载本地 Embedding 模型（首次加载会自动下载）...")
embed_model = SentenceTransformer("BAAI/bge-small-zh-v1.5")

INPUT_DIR = "./jd_data"
OUTPUT_DIR = "./output_data"

# 确保输出目录存在
os.makedirs(OUTPUT_DIR, exist_ok=True)
# ===============================================


def get_content_hash(text):
    """生成文本的简短哈希值，用于唯一命名"""
    return hashlib.md5(text.encode("utf-8")).hexdigest()[:12]


def parse_with_llm(raw_text):
    """调用大模型进行数据清洗和结构化"""
    prompt = f"""
你是一个专业的招聘数据分析师。请阅读以下原始招聘数据，完成两件事：
1. 岗位归一化：根据工作内容，将其归类到一个最贴切的标准岗位名称（如：Java开发、行政文员、外勤技术员）。
2. 标签提取：提取出城市、薪资范围、硬技能、软实力、经验要求、学历要求和隐含工作场景，并剔除福利等干扰项。

输入数据：
{raw_text}

输出格式要求：严格按以下 JSON 格式输出，不要包含任何多余解释。
{{
  "job_title": "标准岗位名称",
  "city": "解析出的城市",
  "salary_range": "解析出的薪资范围",
  "experience_years": "经验要求",
  "education": "学历要求",
  "hard_skills": ["技能1", "技能2"],
  "soft_skills": ["特质1", "特质2"],
  "scenarios": ["场景1", "场景2"]
}}
"""
    response = client.chat.completions.create(
        model="doubao-seed-2.0-code",  # 或是你打算使用的其他模型
        messages=[{"role": "user", "content": prompt}],
        temperature=0.1,
        # response_format={"type": "json_object"}  # 强制大模型返回 JSON 对象
    )

    # 获取返回的文本
    result_text = response.choices[0].message.content.strip()

    # 稍微做下防御性处理，万一模型还是顽皮地带了 ```json 代码块，我们把它剥离掉
    if result_text.startswith("```"):
        result_text = result_text.split("\n", 1)[1].rsplit("\n", 1)[0].strip()
        if result_text.startswith("json"):
            result_text = result_text[4:].strip()

    return json.loads(result_text)


def main():
    # 检索 jd_data 目录下所有的 json 文件
    json_files = glob.glob(os.path.join(INPUT_DIR, "*.json"))

    if not json_files:
        print(f"未在 {INPUT_DIR} 路径下找到任何 JSON 文件，请检查路径。")
        return

    print(f"共找到 {len(json_files)} 个待处理的文件。")

    for file_path in json_files:
        file_hash = get_content_hash(os.path.basename(file_path))

        print(f"\n正在处理: {os.path.basename(file_path)} (Hash: {file_hash})")

        try:
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)

            # 1. 组装原始文本
            raw_jd_text = (
                f"岗位名称: {data.get('job_name', '未知')}\n"
                f"基本信息: {data.get('basic_info', '未知')}\n"
                f"详细内容: {data.get('detail_content', '未知')}"
            )

            # 2. 调用大模型提取结构化数据
            llm_result = parse_with_llm(raw_jd_text)

            # 3. 构造用于向量化的“纯净版”文本（去除噪音，专注匹配）
            skills_str = ", ".join(llm_result.get("hard_skills", []))
            soft_str = ", ".join(llm_result.get("soft_skills", []))
            scenarios_str = ", ".join(llm_result.get("scenarios", []))

            text_to_embed = (
                f"岗位：{llm_result.get('job_title')}。"
                f"硬技能要求：{skills_str}。"
                f"软实力：{soft_str}。"
                f"工作场景：{scenarios_str}。"
                f"学历要求：{llm_result.get('education')}。"
                f"经验要求：{llm_result.get('experience_years')}。"
            )

            # 4. 生成本地向量
            print("正在计算文本向量...")
            embedding = embed_model.encode(text_to_embed).tolist()

            # 5. 组装最终输出的数据结构
            processed_data = {
                # 基础元数据
                "id": file_hash,
                "job_title": llm_result.get("job_title"),
                "city": llm_result.get("city"),
                "salary_range": llm_result.get("salary_range"),
                # 原始文本
                "raw_jd_text": raw_jd_text,
                # AI 结构化数据
                "hard_skills": llm_result.get("hard_skills"),
                "soft_skills": llm_result.get("soft_skills"),
                "experience_years": llm_result.get("experience_years"),
                "education": llm_result.get("education"),
                "scenarios": llm_result.get("scenarios"),
                # 向量数据
                "embedding": embedding,
            }

            # 6. 保存到 /output_data
            output_filename = f"{file_hash}.json"
            output_file_path = os.path.join(OUTPUT_DIR, output_filename)

            with open(output_file_path, "w", encoding="utf-8") as out_f:
                json.dump(processed_data, out_f, ensure_ascii=False, indent=2)

            print(f"成功保存至: {output_file_path}")

        except Exception as e:
            print(f"处理文件 {file_path} 时发生错误: {e}")


if __name__ == "__main__":
    main()
