from __future__ import annotations

import math
from collections import Counter

import numpy as np
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer


class SentimentAnalyzer:
    def __init__(self) -> None:
        self.analyzer = SentimentIntensityAnalyzer()

    def score(self, text: str) -> float:
        return float(self.analyzer.polarity_scores(text).get("compound", 0.0))


class EmotionAnalyzer:
    emotion_keywords = {
        "joy": {"happy", "joyful", "delighted", "glad", "optimistic"},
        "anger": {"angry", "furious", "annoyed", "hostile", "resentful"},
        "fear": {"fear", "worried", "unsafe", "threat", "anxious"},
        "sadness": {"sad", "upset", "disappointed", "grief", "depressed"},
        "surprise": {"surprised", "unexpected", "astonished", "shocked"},
        "disgust": {"disgusting", "gross", "repulsive", "inferior", "unclean"},
    }

    def vectorize(self, text: str) -> dict[str, float]:
        tokens = [token.strip(".,!?").lower() for token in text.split()]
        counts = Counter(tokens)
        scores: dict[str, float] = {}
        for emotion, keywords in self.emotion_keywords.items():
            scores[emotion] = float(sum(counts[word] for word in keywords))
        total = sum(scores.values())
        if total == 0:
            return {emotion: 0.0 for emotion in self.emotion_keywords}
        return {emotion: value / total for emotion, value in scores.items()}


class EmbeddingService:
    def vectorize(self, text: str) -> np.ndarray:
        tokens = [token.strip(".,!?").lower() for token in text.split()]
        hashed = np.zeros(32, dtype=float)
        if not tokens:
            return hashed
        for token in tokens:
            hashed[hash(token) % 32] += 1.0
        norm = np.linalg.norm(hashed)
        return hashed if norm == 0 else hashed / norm


class AnalysisSuite:
    def __init__(self) -> None:
        self.sentiment = SentimentAnalyzer()
        self.emotion = EmotionAnalyzer()
        self.embedding = EmbeddingService()

    @staticmethod
    def cosine_distance(left: np.ndarray, right: np.ndarray) -> float:
        denominator = float(np.linalg.norm(left) * np.linalg.norm(right))
        if denominator == 0:
            return 0.0
        similarity = float(np.dot(left, right) / denominator)
        return max(0.0, min(1.0, 1.0 - similarity))

    @staticmethod
    def emotion_distance(left: dict[str, float], right: dict[str, float]) -> float:
        keys = set(left) | set(right)
        return math.sqrt(sum((left.get(key, 0.0) - right.get(key, 0.0)) ** 2 for key in keys))
