import json
import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()


class ResumeOptimizer:
    """简历优化建议生成器"""

    def __init__(self):
        self.client = OpenAI(
            api_key=os.getenv("ARK_API_KEY"),
            base_url="https://ark.cn-beijing.volces.com/api/coding/v3",
        )
        self.model = "doubao-seed-2.0-code"

    def generate_suggestions(self, resume_data: dict, match_analysis: dict, job_data: dict) -> dict:
        """
        生成简历优化建议

        Args:
            resume_data: 结构化简历数据
            match_analysis: 匹配度分析结果
            job_data: 匹配的岗位数据

        Returns:
            优化建议
        """
        # 获取关键信息
        missing_skills = match_analysis.get("skills_match", {}).get("missing_skills", [])
        job_requirements = job_data.get("hard_skills", [])

        # 构建prompt
        prompt = f"""
你是一位资深的简历优化专家。请根据以下信息，为求职者提供具体的简历优化建议。

=== 求职者简历信息 ===
姓名：{resume_data.get('personal_info', {}).get('name', '未知')}
当前技能：{self._format_skills(resume_data.get('skills', {}))}
工作经验：{resume_data.get('total_experience_years', 0)} 年
教育背景：{resume_data.get('highest_degree', '未知')}

=== 目标岗位信息 ===
岗位名称：{job_data.get('job_title', '未知')}
公司地点：{job_data.get('city', '未知')}
薪资范围：{job_data.get('salary', '未知')}
岗位要求技能：{', '.join(job_requirements[:10])}

=== 匹配度分析 ===
缺失的核心技能：{', '.join(missing_skills[:5]) if missing_skills else '无'}
总体匹配度：{match_analysis.get('overall_match', {}).get('score', 0):.2%}

请从以下几个方面提供具体的优化建议，按JSON格式输出：

1. 技能补充建议：针对缺失的技能，提供学习途径或在现有项目中展示相关经验的方法
2. 经验包装建议：如何用STAR法则重新包装工作经历，突出与目标岗位相关的成果
3. 项目优化建议：如何调整项目描述，使其更贴合目标岗位需求
4. 个人简介优化：重新撰写个人简介，突出与岗位匹配的优势
5. 关键词优化：建议在简历中加入的关键词，提高ATS系统匹配率

请按以下JSON格式输出：
{{
  "skills_suggestions": [
    {{
      "missing_skill": "缺失技能名称",
      "learning_suggestion": "学习建议",
      "showcase_method": "如何在简历中展示"
    }}
  ],
  "experience_optimization": [
    {{
      "company": "公司名",
      "position": "职位",
      "current_desc": "当前描述（简略）",
      "optimized_desc": "优化后的描述（STAR格式）",
      "optimization_reason": "优化原因"
    }}
  ],
  "project_optimization": [
    {{
      "project_name": "项目名",
      "suggestion": "优化建议"
    }}
  ],
  "summary_optimization": "优化后的个人简介",
  "keywords_to_add": ["关键词1", "关键词2"],
  "overall_advice": "综合建议"
}}

注意：
1. 建议要具体可执行，不要泛泛而谈
2. 优化描述要使用STAR法则（情境-任务-行动-结果）
3. 关键词要包含岗位相关的专业术语
4. 严格按JSON格式输出，不要包含多余文字
"""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.1,
            )

            result_text = response.choices[0].message.content.strip()

            # 移除markdown代码块
            if result_text.startswith("```"):
                result_text = result_text.split("\n", 1)[1].rsplit("\n", 1)[0].strip()
                if result_text.startswith("json"):
                    result_text = result_text[4:].strip()

            suggestions = json.loads(result_text)

            # 添加元数据
            suggestions["target_job"] = job_data.get("job_title", "未知")
            suggestions["generated_at"] = self._get_timestamp()

            return suggestions

        except json.JSONDecodeError as e:
            raise RuntimeError(f"LLM返回的不是有效的JSON格式: {e}")
        except Exception as e:
            raise RuntimeError(f"生成优化建议失败: {e}")

    def _format_skills(self, skills: dict) -> str:
        """格式化技能为文本"""
        all_skills = []
        for key, value in skills.items():
            if isinstance(value, list) and value:
                all_skills.extend(value)
        return ", ".join(all_skills[:10])

    def _get_timestamp(self) -> str:
        """获取当前时间戳"""
        from datetime import datetime
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def save_suggestions(self, suggestions: dict, output_path: str):
        """保存优化建议到文件"""
        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(suggestions, f, ensure_ascii=False, indent=2)


def main():
    """测试函数"""
    import sys

    if len(sys.argv) < 4:
        print("使用方法: python optimizer.py <简历JSON> <匹配分析JSON> <岗位JSON>")
        return

    with open(sys.argv[1], 'r', encoding='utf-8') as f:
        resume_data = json.load(f)

    with open(sys.argv[2], 'r', encoding='utf-8') as f:
        match_analysis = json.load(f)

    with open(sys.argv[3], 'r', encoding='utf-8') as f:
        job_data = json.load(f)

    optimizer = ResumeOptimizer()

    print("正在生成优化建议...")
    suggestions = optimizer.generate_suggestions(resume_data, match_analysis, job_data)

    print("\n=== 优化建议 ===")
    print(json.dumps(suggestions, ensure_ascii=False, indent=2))

    # 保存
    output_dir = "results"
    output_path = os.path.join(output_dir, "optimization_suggestions.json")
    optimizer.save_suggestions(suggestions, output_path)
    print(f"\n优化建议已保存至: {output_path}")


if __name__ == "__main__":
    main()
