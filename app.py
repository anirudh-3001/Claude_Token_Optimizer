from flask import Flask, request, jsonify
from markitdown import MarkItDown
from flask_cors import CORS
import os, traceback
import tiktoken
from pdfminer.high_level import extract_text as pdfminer_extract

app = Flask(__name__)
CORS(app)

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def count_tokens(text):
    enc = tiktoken.get_encoding("cl100k_base")
    return len(enc.encode(text))

@app.route("/")
def home():
    return "Claude Token Optimizer Running"

@app.route("/health")
def health():
    return jsonify({"status": "ok"})

@app.route("/convert", methods=["POST"])
def convert():
    if "file" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    file = request.files["file"]
    if not file.filename:
        return jsonify({"error": "Empty filename"}), 400

    filepath = os.path.join(UPLOAD_FOLDER, file.filename)

    try:
        file.save(filepath)
        ext = os.path.splitext(file.filename)[1].lower()
        markdown_text = ""

        if ext == ".pdf":
            markdown_text = pdfminer_extract(filepath) or ""
            print(f"[debug] pdfminer extracted {len(markdown_text)} chars")
        else:
            md = MarkItDown()
            result = md.convert(filepath)
            markdown_text = (
                getattr(result, "text_content", None)
                or getattr(result, "markdown", None)
                or ""
            )

        if not markdown_text.strip():
            return jsonify({"error": "Could not extract text. File may be scanned or image-only."}), 422

        # "without tool" — raw file size ÷ 4 (1 token ≈ 4 bytes)
        raw_file_size = os.path.getsize(filepath)
        tokens_raw = raw_file_size // 4

        # "with tool" — actual cleaned markdown tokens
        cleaned = "\n".join(line for line in markdown_text.splitlines() if line.strip())
        tokens_cleaned = count_tokens(cleaned)

        return jsonify({
            "filename": file.filename,
            "tokens_raw": tokens_raw,
            "tokens_cleaned": tokens_cleaned,
            "markdown": cleaned,
        })

    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500

    finally:
        if os.path.exists(filepath):
            os.remove(filepath)

if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)