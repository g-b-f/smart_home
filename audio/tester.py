import os
import json
from datetime import datetime
from pathlib import Path

from flask import Flask, request, jsonify
from litellm import transcription

app = Flask(__name__)

with open(Path(__file__).parent.parent/ "API_key.json") as f:
    keys = json.load(f)
    os.environ["OPENAI_API_KEY"] = keys["openai"]

UPLOAD_FOLDER = "recordings"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

@app.route("/voice", methods=["POST"])
def receive_audio():
    print("recieved")
    if "file" not in request.files:
        return jsonify({"error": "No file key found"}), 400

    audio_file = request.files["file"]
    if audio_file.filename == "":
        return jsonify({"error": "Empty filename"}), 400

    ext = os.path.splitext(audio_file.filename)[1] or ".m4a"
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    save_path = os.path.join(UPLOAD_FOLDER, f"note_{timestamp}{ext}")
    audio_file.save(save_path)

    # 2. Transcribe with LiteLLM
    with open(save_path, "rb") as f:
        response = transcription(
            model="whisper-1",  # Or "groq/whisper-large-v3-turbo" for faster/cheaper runs
            file=f
        )

    transcript_text = response.text
    print(f"Transcript: {transcript_text}")

    # 3. Return the transcript to Tasker so you can see/verify it
    return jsonify({
        "status": "success",
        "transcript": transcript_text
    }), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)

