import json
import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()


class ResumeParser:
    """简历结构化解析器，使用LLM提取关键信息"""

    def __init__(self):
        self.client = OpenAI(
            api_key=os.getenv("ARK_API_KEY"),
            base_url="https://ark.cn-beijing.volces.com/api/coding/v3",
        )
        self.model = "doubao-seed-2.0-code"

    def parse(self, resume_text: str) -> dict:
        """
        解析简历文本，提取结构化信息

        Args:
            resume_text: 简历文本内容

        Returns:
            结构化的简历信息字典
        """
        prompt = f"""
你是一个专业的简历分析师。请仔细阅读以下简历内容，提取出关键信息并按指定格式输出。

简历内容：
{resume_text}

请按以下JSON格式输出，注意字段必须完整：
{{
  "personal_info": {{
    "name": "姓名",
    "phone": "电话",
    "email": "邮箱",
    "location": "所在地"
  }},
  "education": [
    {{
      "school": "学校名称",
      "major": "专业",
      "degree": "学历（本科/硕士/博士等）",
      "start_date": "入学时间",
      "end_date": "毕业时间",
      "is_graduated": true
    }}
  ],
  "work_experience": [
    {{
      "company": "公司名称",
      "position": "职位",
      "start_date": "开始时间",
      "end_date": "结束时间",
      "description": "工作内容描述",
      "achievements": ["成就1", "成就2"]
    }}
  ],
  "skills": {{
    "programming_languages": ["编程语言"],
    "frameworks": ["框架"],
    "tools": ["工具"],
    "databases": ["数据库"],
    "soft_skills": ["软技能"],
    "languages": ["语言能力"],
    "other_skills": ["其他技能"]
  }},
  "projects": [
    {{
      "name": "项目名称",
      "role": "角色",
      "description": "项目描述",
      "technologies": ["技术栈"],
      "achievements": ["项目成果"]
    }}
  ],
  "certifications": ["证书1", "证书2"],
  "summary": "个人简介/职业目标",
  "total_experience_years": 0,
  "highest_degree": "最高学历"
}}

注意事项：
1. 如果某些信息在简历中未找到，请使用空字符串或空数组
2. 时间格式尽量统一，如"2021-01"或"2021年1月"
3. total_experience_years 根据工作经历估算总工作年限（浮点数）
4. highest_degree 填写最高学历
5. 严格输出JSON格式，不要包含任何额外文字
"""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.1,
            )

            result_text = response.choices[0].message.content.strip()

            # 移除可能存在的markdown代码块标记
            if result_text.startswith("```"):
                result_text = result_text.split("\n", 1)[1].rsplit("\n", 1)[0].strip()
                if result_text.startswith("json"):
                    result_text = result_text[4:].strip()

            resume_data = json.loads(result_text)

            # 添加原始文本
            resume_data["raw_text"] = resume_text

            return resume_data

        except json.JSONDecodeError as e:
            raise RuntimeError(f"LLM返回的不是有效的JSON格式: {e}")
        except Exception as e:
            raise RuntimeError(f"简历解析失败: {e}")

    def save_structured_data(self, data: dict, output_path: str):
        """
        保存结构化数据到JSON文件

        Args:
            data: 结构化数据
            output_path: 输出文件路径
        """
        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def get_skills_text(self, data: dict) -> str:
        """
        将所有技能组合成文本，用于向量匹配

        Args:
            data: 结构化简历数据

        Returns:
            技能文本
        """
        skills = data.get("skills", {})

        all_skills = []
        all_skills.extend(skills.get("programming_languages", []))
        all_skills.extend(skills.get("frameworks", []))
        all_skills.extend(skills.get("tools", []))
        all_skills.extend(skills.get("databases", []))
        all_skills.extend(skills.get("soft_skills", []))
        all_skills.extend(skills.get("languages", []))
        all_skills.extend(skills.get("other_skills", []))

        return ", ".join(all_skills)

    def get_experience_summary(self, data: dict) -> str:
        """
        获取工作经历摘要文本

        Args:
            data: 结构化简历数据

        Returns:
            经历摘要
        """
        experiences = data.get("work_experience", [])

        summary_parts = []
        for exp in experiences:
            company = exp.get("company", "")
            position = exp.get("position", "")
            description = exp.get("description", "")
            summary_parts.append(f"{company} {position}: {description}")

        return " | ".join(summary_parts)


def main():
    """测试函数"""
    import sys

    if len(sys.argv) < 2:
        print("使用方法: python resume_parser.py <简历文本文件>")
        return

    text_path = sys.argv[1]

    with open(text_path, 'r', encoding='utf-8') as f:
        resume_text = f.read()

    parser = ResumeParser()

    print("正在解析简历...")
    resume_data = parser.parse(resume_text)

    print("\n=== 结构化数据 ===")
    print(json.dumps(resume_data, ensure_ascii=False, indent=2))

    # 保存到文件
    output_dir = "results"
    output_path = os.path.join(output_dir, "resume_structured.json")
    parser.save_structured_data(resume_data, output_path)
    print(f"\n结构化数据已保存至: {output_path}")


if __name__ == "__main__":
    main()
