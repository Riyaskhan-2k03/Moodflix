import os
import requests

TMDB_API_KEY = os.getenv("TMDB_API_KEY")
TMDB_URL = "https://api.themoviedb.org/3"

EMOTION_GENRE_MAP = {
    "happy": ["Comedy", "Romance", "Adventure"],
    "sad": ["Family", "Animation", "Drama"],
    "angry": ["Action", "Thriller"],
    "neutral": ["Drama", "Mystery"],
    "surprise": ["Sci-Fi", "Fantasy"],
    "fear": ["Horror", "Thriller"],
    "default": ["Drama"]
}

def fetch_movies_for_emotion(emotion, max_per_genre=3):
    if not TMDB_API_KEY:
        raise RuntimeError("TMDB_API_KEY not set in environment")

    key = emotion.lower() if emotion and emotion.lower() in EMOTION_GENRE_MAP else "default"
    genres = EMOTION_GENRE_MAP.get(key, EMOTION_GENRE_MAP["default"])[:3]

    results = []
    for g in genres:
        url = f"{TMDB_URL}/search/movie"
        params = {"api_key": TMDB_API_KEY, "query": g, "page": 1}
        try:
            r = requests.get(url, params=params, timeout=10)
            r.raise_for_status()
            data = r.json()
            items = data.get("results", [])[:max_per_genre]
            for m in items:
                results.append({
                    "title": m.get("title"),
                    "overview": m.get("overview"),
                    "poster": f"https://image.tmdb.org/t/p/w500{m.get('poster_path')}" if m.get('poster_path') else None,
                    "release_date": m.get("release_date"),
                    "tmdb_id": m.get("id")
                })
        except Exception as e:
            print(f"Error fetching for genre {g}: {e}")

    seen = set()
    deduped = []
    for m in results:
        if m["tmdb_id"] not in seen:
            seen.add(m["tmdb_id"])
            deduped.append(m)

    return deduped