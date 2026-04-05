import json
import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()


class ResumeGenerator:
    """优化版简历生成器"""

    def __init__(self):
        self.client = OpenAI(
            api_key=os.getenv("ARK_API_KEY"),
            base_url="https://ark.cn-beijing.volces.com/api/coding/v3",
        )
        self.model = "doubao-seed-2.0-code"

    def generate_optimized_resume(self, resume_data: dict, suggestions: dict, job_data: dict) -> str:
        """
        生成优化版简历

        Args:
            resume_data: 原始结构化简历数据
            suggestions: 优化建议
            job_data: 目标岗位信息

        Returns:
            优化后的简历（Markdown格式）
        """
        # 构建prompt
        prompt = f"""
你是一位专业的简历撰写专家。请根据原始简历和优化建议，生成一份针对目标岗位的优化版简历。

=== 原始简历信息 ===
{json.dumps(resume_data, ensure_ascii=False, indent=2)}

=== 优化建议 ===
{json.dumps(suggestions, ensure_ascii=False, indent=2)}

=== 目标岗位信息 ===
岗位名称：{job_data.get('job_title', '未知')}
公司地点：{job_data.get('city', '未知')}
岗位技能要求：{', '.join(job_data.get('hard_skills', []))}
岗位软技能要求：{', '.join(job_data.get('soft_skills', []))}

请生成一份优化后的简历，要求：

1. **格式**：使用Markdown格式
2. **结构**：包含以下部分
   - 个人信息（姓名、联系方式、邮箱、所在地）
   - 个人简介/职业目标（针对目标岗位优化）
   - 核心技能（分类展示，突出岗位要求技能）
   - 工作经历（使用STAR法则重写每个经历，突出相关成果）
   - 项目经历（突出与目标岗位相关的技术栈和成果）
   - 教育背景
   - 证书/荣誉（如有）

3. **优化要点**：
   - 在个人简介中突出与目标岗位匹配的优势
   - 在技能部分优先展示岗位要求的技能
   - 工作经历描述使用STAR法则（情境-任务-行动-结果）
   - 量化成果，使用具体数字
   - 自然地嵌入岗位相关的关键词
   - 保持真实，不编造经历

4. **注意事项**：
   - 保持内容真实，只优化表达方式
   - 突出与目标岗位相关的经验和技能
   - 使用专业的求职语言
   - 简历长度控制在2-3页

请直接输出Markdown格式的简历，不要包含其他说明文字。
"""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.1,
            )

            resume_text = response.choices[0].message.content.strip()

            # 清理可能的markdown代码块标记
            if resume_text.startswith("```"):
                resume_text = resume_text.split("\n", 1)[1].rsplit("\n", 1)[0].strip()
                if resume_text.startswith("markdown"):
                    resume_text = resume_text[8:].strip()

            return resume_text

        except Exception as e:
            raise RuntimeError(f"生成优化简历失败: {e}")

    def save_resume(self, resume_text: str, output_path: str):
        """
        保存优化版简历

        Args:
            resume_text: 简历文本
            output_path: 输出文件路径
        """
        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(resume_text)

    def add_metadata_section(self, resume_text: str, metadata: dict) -> str:
        """
        在简历开头添加元数据说明

        Args:
            resume_text: 简历文本
            metadata: 元数据信息

        Returns:
            添加元数据后的简历文本
        """
        metadata_section = f"""
<!-- 优化版简历元数据 -->
- 生成时间: {metadata.get('generated_at', '未知')}
- 目标岗位: {metadata.get('target_job', '未知')}
- 优化方向: 针对岗位需求优化
- 注意事项: 此简历已根据目标岗位需求进行优化，请根据实际情况调整后使用

---

"""

        return metadata_section + resume_text


def main():
    """测试函数"""
    import sys

    if len(sys.argv) < 4:
        print("使用方法: python resume_generator.py <简历JSON> <优化建议JSON> <岗位JSON>")
        return

    with open(sys.argv[1], 'r', encoding='utf-8') as f:
        resume_data = json.load(f)

    with open(sys.argv[2], 'r', encoding='utf-8') as f:
        suggestions = json.load(f)

    with open(sys.argv[3], 'r', encoding='utf-8') as f:
        job_data = json.load(f)

    generator = ResumeGenerator()

    print("正在生成优化版简历...")
    optimized_resume = generator.generate_optimized_resume(resume_data, suggestions, job_data)

    # 添加元数据
    metadata = {
        "generated_at": suggestions.get("generated_at", ""),
        "target_job": suggestions.get("target_job", "")
    }
    optimized_resume = generator.add_metadata_section(optimized_resume, metadata)

    print("\n=== 优化版简历 ===")
    print(optimized_resume[:500] + "..." if len(optimized_resume) > 500 else optimized_resume)

    # 保存
    output_dir = "results"
    output_path = os.path.join(output_dir, "resume_optimized.md")
    generator.save_resume(optimized_resume, output_path)
    print(f"\n优化版简历已保存至: {output_path}")


if __name__ == "__main__":
    main()
