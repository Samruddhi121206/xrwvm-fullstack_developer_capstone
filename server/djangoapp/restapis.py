import os
from urllib.parse import quote
import requests
from dotenv import load_dotenv

load_dotenv()

backend_url = os.getenv(
    'backend_url', default="http://localhost:3030").strip().rstrip('/')
sentiment_analyzer_url = os.getenv(
    'sentiment_analyzer_url',
    default="http://localhost:5050/").strip().rstrip('/')


def get_request(endpoint, **kwargs):
    try:
        response = requests.get(
            backend_url + endpoint, params=kwargs, timeout=20)
        response.raise_for_status()
        return response.json()
    except (requests.RequestException, ValueError) as err:
        print(f"GET {endpoint} failed: {err}")
        return None


def analyze_review_sentiments(text):
    request_url = f"{sentiment_analyzer_url}/analyze/{quote(text, safe='')}"
    try:
        response = requests.get(request_url, timeout=20)
        response.raise_for_status()
        return response.json()
    except (requests.RequestException, ValueError) as err:
        print(f"Sentiment analysis failed: {err}")
        return None


def post_review(data_dict):
    response = requests.post(
        backend_url + "/insert_review", json=data_dict, timeout=20)
    response.raise_for_status()
    return response.json()
