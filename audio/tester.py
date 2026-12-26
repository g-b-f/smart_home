import os
from datetime import datetime
from flask import Flask, request, jsonify

app = Flask(__name__)

# Folder where audio files will be saved
UPLOAD_FOLDER = "recordings"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

@app.route("/voice", methods=["POST"])
def receive_audio():
    # Check if the 'file' key is present in the request
    if "file" not in request.files:
        return jsonify({"error": "No file key found. Make sure parameter name is 'file'"}), 400

    audio_file = request.files["file"]

    if audio_file.filename == "":
        return jsonify({"error": "Empty filename"}), 400

    # Preserve the original extension (e.g., .mp4, .m4a, .3gp) or default to .m4a
    ext = os.path.splitext(audio_file.filename)[1] or ".m4a"
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    save_path = os.path.join(UPLOAD_FOLDER, f"note_{timestamp}{ext}")

    # Save the file to disk
    audio_file.save(save_path)
    print(f"Saved new voice note: {save_path}")

    # This response text will show up in your Android Toast / Flash popup
    return jsonify({
        "status": "success",
        "message": f"Saved {os.path.basename(save_path)}"
    }), 200

if __name__ == "__main__":
    # host="0.0.0.0" allows your phone on the same Wi-Fi/Tailscale network to connect
    app.run(host="0.0.0.0", port=5000, debug=True)

