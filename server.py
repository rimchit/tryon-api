from flask import Flask, request, send_file, jsonify
from gradio_client import Client
import uuid
import requests
from io import BytesIO

app = Flask(__name__)

client = Client("weshopai/weshopai-virtual-try-on")


@app.route("/tryon", methods=["POST"])
def tryon():
    if "kiyim" not in request.files or "odam" not in request.files:
        return jsonify({"error": "kiyim va odam rasmlari kerak"}), 400

    kiyim = request.files["kiyim"]
    odam = request.files["odam"]

    try:
        print("🚀 Gradio ishlayapti...")

        # 🔥 diskka saqlamaymiz!
        result = client.predict(
            main_image=kiyim,
            background_image=odam,
            api_name="/generate_image",
            timeout=120
        )

        print("✅ RESULT:", result)

        # 🔥 universal fix
        if isinstance(result, list):
            result = result[0]

        if isinstance(result, str) and result.startswith("http"):
            r = requests.get(result, timeout=60)
            return send_file(BytesIO(r.content), mimetype="image/jpeg")

        elif isinstance(result, str):
            return send_file(result, mimetype="image/jpeg")

        else:
            return jsonify({"error": "Noma'lum format"}), 500

    except Exception as e:
        return jsonify({"error": str(e)}), 500
