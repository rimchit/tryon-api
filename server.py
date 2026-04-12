from flask import Flask, request, send_file, jsonify
from gradio_client import Client, handle_file
import os
import shutil
import uuid
import requests  # 🔥 qo‘shildi

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
RESULT_FOLDER = "results"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(RESULT_FOLDER, exist_ok=True)

client = Client("weshopai/weshopai-virtual-try-on")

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

        # 🔥 ENG MUHIM FIX
        if isinstance(result, str) and result.startswith("http"):
            r = requests.get(result)
            with open(result_path, "wb") as f:
                f.write(r.content)
        else:
            shutil.copy(result, result_path)

        return send_file(result_path, mimetype="image/jpeg")

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        if os.path.exists(kiyim_path):
            os.remove(kiyim_path)
        if os.path.exists(odam_path):
            os.remove(odam_path)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
