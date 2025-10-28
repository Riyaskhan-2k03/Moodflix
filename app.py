import os
from flask import Flask, jsonify
from flask_cors import CORS
import cv2
from deepface import DeepFace
from movie_recommender import fetch_movies_for_emotion
from dotenv import load_dotenv

# Load .env
load_dotenv()

PORT = int(os.getenv("PORT", 5000))

app = Flask(__name__)
CORS(app)

def detect_emotion_from_webcam(timeout_frames=30):
    cap = cv2.VideoCapture(0)
    emotion = "neutral"

    if not cap.isOpened():
        print("Webcam not available")
        return emotion

    frames_checked = 0
    while frames_checked < timeout_frames:
        ret, frame = cap.read()
        frames_checked += 1
        if not ret:
            continue

        try:
            resp = DeepFace.analyze(frame, actions=['emotion'], enforce_detection=False)
            if isinstance(resp, list) and len(resp) > 0:
                resp = resp[0]
            dominant = resp.get('dominant_emotion')
            if dominant:
                emotion = dominant.lower()
                break
        except Exception as e:
            print(f"DeepFace analyze error: {e}")
            continue

    cap.release()
    return emotion

@app.route('/recommend', methods=['GET'])
def recommend():
    mood = detect_emotion_from_webcam()
    try:
        movies = fetch_movies_for_emotion(mood)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

    return jsonify({"mood": mood, "recommendations": movies})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=PORT, debug=True)