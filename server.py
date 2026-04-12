from flask import Flask, request, send_file, jsonify
from gradio_client import Client, handle_file
import os
import shutil
import uuid
import requests

app = Flask(__name__)

# 🔥 LIMIT (katta fayl muammosi uchun)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB

UPLOAD_FOLDER = "uploads"
RESULT_FOLDER = "results"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(RESULT_FOLDER, exist_ok=True)

client = Client("weshopai/weshopai-virtual-try-on")


@app.route("/")
def home():
    return "API ishlayapti 🚀"


@app.route("/tryon", methods=["POST"])
def tryon():
    if "kiyim" not in request.files or "odam" not in request.files:
        return jsonify({"error": "kiyim va odam rasmlari kerak"}), 400

    kiyim = request.files["kiyim"]
    odam = request.files["odam"]

    uid = str(uuid.uuid4())[:8]

    kiyim_path = f"{UPLOAD_FOLDER}/{uid}_kiyim.jpg"
    odam_path = f"{UPLOAD_FOLDER}/{uid}_odam.jpg"
    result_path = f"{RESULT_FOLDER}/{uid}_natija.jpg"

    kiyim.save(kiyim_path)
    odam.save(odam_path)

    try:
        print("🚀 Gradio ishlayapti...")

        result = client.predict(
            main_image=handle_file(kiyim_path),
            background_image=handle_file(odam_path),
            api_name="/generate_image"
        )

        print("✅ RESULT:", result)

        # 🔥 UNIVERSAL FIX (HAMMA HOLAT UCHUN)

        # 1. Agar list bo‘lsa
        if isinstance(result, list):
            result = result[0]

        # 2. Agar URL bo‘lsa
        if isinstance(result, str) and result.startswith("http"):
            r = requests.get(result, timeout=60)
            with open(result_path, "wb") as f:
                f.write(r.content)

        # 3. Agar local file path bo‘lsa
        elif isinstance(result, str) and os.path.exists(result):
            shutil.copy(result, result_path)

        else:
            return jsonify({"error": f"Noma'lum result formati: {result}"}), 500

        return send_file(result_path, mimetype="image/jpeg")

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        # 🔥 tozalash
        if os.path.exists(kiyim_path):
            os.remove(kiyim_path)
        if os.path.exists(odam_path):
            os.remove(odam_path)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
