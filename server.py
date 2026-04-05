import os
import tempfile
import json
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from resume_analyzer import ResumeAnalyzer

app = Flask(__name__)
CORS(app)

UPLOAD_FOLDER = tempfile.gettempdir()
ALLOWED_EXTENSIONS = {"pdf"}


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route("/")
def index():
    return send_from_directory(".", "site.html")


@app.route("/upload-pdf", methods=["POST"])
def upload_pdf():
    """
    处理PDF上传并返回分析结果

    Returns:
        JSON响应，包含：
        - success: 是否成功
        - message: 状态消息
        - data: 分析结果（优化建议等）
    """
    try:
        if "pdf" not in request.files:
            return jsonify({"success": False, "message": "未上传文件"}), 400

        file = request.files["pdf"]

        if file.filename == "":
            return jsonify({"success": False, "message": "未选择文件"}), 400

        if not allowed_file(file.filename):
            return jsonify({"success": False, "message": "仅支持PDF文件"}), 400

        temp_path = os.path.join(UPLOAD_FOLDER, file.filename)
        file.save(temp_path)
        print(f"📁 文件已保存至: {temp_path}")

        analyzer = ResumeAnalyzer()
        result = analyzer.analyze(temp_path)

        if os.path.exists(temp_path):
            os.remove(temp_path)
            print(f"🗑️  临时文件已删除: {temp_path}")

        if result is None:
            return jsonify(
                {"success": False, "message": "未找到匹配的岗位，无法生成优化建议"}
            ), 400

        response_data = {
            "matched_job": result["matched_job"],
            "score_result": result["score_result"],
            "suggestions": result["suggestions"],
            "report": result["report"],
        }

        return jsonify({"success": True, "message": "分析完成", "data": response_data})

    except Exception as e:
        print(f"❌ 处理失败: {e}")
        import traceback

        traceback.print_exc()

        return jsonify({"success": False, "message": f"处理失败: {str(e)}"}), 500


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("   🚀 Flask服务器启动")
    print("=" * 60)
    print("📍 访问地址: http://localhost:5000")
    print("📁 上传接口: /upload-pdf (POST)")
    print("=" * 60 + "\n")

    app.run(host="0.0.0.0", port=5000, debug=True)
