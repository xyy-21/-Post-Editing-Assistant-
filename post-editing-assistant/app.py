"""译后编辑助手 - Flask 后端入口。

启动：python app.py
访问：http://127.0.0.1:5000
"""

import os
from flask import Flask, jsonify, request, send_from_directory

from dotenv import load_dotenv
load_dotenv()

from checker.terminology import check_terminology
from checker.consistency import check_consistency
from checker.ai_review import ai_review

app = Flask(__name__, static_folder="static", static_url_path="")


@app.route("/")
def index():
    return send_from_directory("static", "index.html")


@app.route("/api/check", methods=["POST"])
def check():
    data = request.get_json(silent=True) or {}
    source = data.get("source", "")
    target = data.get("target", "")
    glossary = data.get("glossary", "")
    use_ai = data.get("use_ai", True)

    if not source.strip() or not target.strip():
        return jsonify({"error": "原文和译文不能为空"}), 400

    issues = []
    issues += check_terminology(source, target, glossary)
    issues += check_consistency(source, target)
    if use_ai:
        issues += ai_review(source, target)

    level_order = {"error": 0, "warning": 1, "info": 2}
    issues.sort(key=lambda x: level_order.get(x.get("level"), 3))

    return jsonify({
        "count": len(issues),
        "issues": issues,
        "summary": {
            "error": sum(1 for i in issues if i.get("level") == "error"),
            "warning": sum(1 for i in issues if i.get("level") == "warning"),
            "info": sum(1 for i in issues if i.get("level") == "info"),
        },
    })


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
