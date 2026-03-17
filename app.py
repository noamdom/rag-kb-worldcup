from flask import Flask, request, jsonify, render_template
from bedrock_utils import ask, sync_knowledge_base
from s3_utils import upload_to_s3

app = Flask(__name__)


@app.get("/health")
def health():
    return jsonify({"status": "ok"})


@app.get("/")
def index():
    return render_template("index.html")


@app.post("/ask")
def ask_route():
    data = request.get_json(silent=True) or {}
    question = data.get("question", "").strip()

    if not question:
        print
        return jsonify({"error": "question is required"}), 400

    try:
        result = ask(question)
        return jsonify(result)
    except Exception as e:
        print(f"Error processing question: {e}")
        return jsonify({"error": str(e)}), 500


ALLOWED_EXTENSIONS = {".txt", ".csv", ".md"}


@app.post("/upload")
def upload_route():
    file = request.files.get("file")
    if not file or not file.filename:
        return jsonify({"error": "no file provided"}), 400

    ext = "." + file.filename.rsplit(".", 1)[-1].lower() if "." in file.filename else ""
    if ext not in ALLOWED_EXTENSIONS:
        return jsonify({"error": f"unsupported file type. Allowed: {', '.join(ALLOWED_EXTENSIONS)}"}), 400

    try:
        upload_to_s3(file, file.filename)
        result = sync_knowledge_base()
        return jsonify(result)
    except Exception as e:
        print(f"Error during upload/sync: {e}")
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True, port=5000)