
import re
import pandas as pd

from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class BankingAIEngine:

    def __init__(self, dataset_path=None, confidence_threshold=0.25):

        if dataset_path is None:
            dataset_path = (
                Path(__file__).resolve().parents[1]
                / "dataset"
                / "banking_faq.csv"
            )

        self.dataset_path = Path(dataset_path)
        self.confidence_threshold = confidence_threshold

        self.faq_data = None
        self.vectorizer = None
        self.faq_vectors = None

        self.load_dataset()

    def preprocess(self, text):
        text = str(text).lower()
        text = re.sub(r"[^a-z0-9\s]", " ", text)
        text = re.sub(r"\s+", " ", text).strip()
        return text

    def load_dataset(self):

        if not self.dataset_path.exists():
            raise FileNotFoundError(
                f"Dataset not found: {self.dataset_path}"
            )

        self.faq_data = pd.read_csv(self.dataset_path)

        required_columns = {
            "category",
            "question",
            "answer"
        }

        missing = required_columns - set(self.faq_data.columns)

        if missing:
            raise ValueError(
                f"Missing dataset columns: {missing}"
            )

        self.faq_data = self.faq_data.dropna(
            subset=["question", "answer"]
        ).reset_index(drop=True)

        if self.faq_data.empty:
            raise ValueError("The banking FAQ dataset is empty.")

        if "keywords" not in self.faq_data.columns:
            self.faq_data["keywords"] = ""

        self.faq_data["search_text"] = (
            self.faq_data["question"].fillna("")
            + " "
            + self.faq_data["keywords"].fillna("")
        ).apply(self.preprocess)

        self.vectorizer = TfidfVectorizer(
            ngram_range=(1, 2),
            stop_words="english",
            sublinear_tf=True
        )

        self.faq_vectors = self.vectorizer.fit_transform(
            self.faq_data["search_text"]
        )

    def is_security_question(self, question):

        sensitive_patterns = [
            r"\bshare\b.*\b(otp|pin|password|cvv)\b",
            r"\b(give|send|tell|reveal)\b.*\b(otp|pin|password|cvv)\b",
            r"\b(otp|pin|password|cvv)\b.*\bshare\b",
        ]

        text = self.preprocess(question)

        return any(
            re.search(pattern, text)
            for pattern in sensitive_patterns
        )

    def get_response(self, question):

        if not question or not question.strip():
            return {
                "success": False,
                "answer": "Please enter a banking question.",
                "confidence": 0.0,
                "category": "General",
                "intent": None,
                "matched_question": None
            }

        if self.is_security_question(question):
            return {
                "success": True,
                "answer": (
                    "Never share your OTP, PIN, password or CVV "
                    "with anyone. Banks do not require you to "
                    "disclose these confidential details. "
                    "Use only official banking channels."
                ),
                "confidence": 1.0,
                "category": "Security",
                "intent": "credential_safety",
                "matched_question": None
            }

        processed_question = self.preprocess(question)

        question_vector = self.vectorizer.transform(
            [processed_question]
        )

        similarity_scores = cosine_similarity(
            question_vector,
            self.faq_vectors
        ).flatten()

        best_index = similarity_scores.argmax()
        best_score = float(similarity_scores[best_index])

        if best_score < self.confidence_threshold:
            return {
                "success": False,
                "answer": (
                    "I'm sorry, I couldn't find a sufficiently "
                    "relevant answer in my banking knowledge base. "
                    "Please rephrase your question or contact "
                    "your bank through its official support channel."
                ),
                "confidence": round(best_score, 3),
                "category": "General",
                "intent": None,
                "matched_question": None
            }

        matched_row = self.faq_data.iloc[best_index]

        return {
            "success": True,
            "answer": str(matched_row["answer"]),
            "confidence": round(best_score, 3),
            "category": str(matched_row["category"]),
            "intent": str(matched_row["intent"])
                if "intent" in self.faq_data.columns
                else None,
            "matched_question": str(matched_row["question"])
        }


if __name__ == "__main__":

    engine = BankingAIEngine()

    test_questions = [
        "My UPI money got deducted but payment failed",
        "I lost my ATM card",
        "How do I calculate my loan EMI?",
        "Someone is asking for my OTP",
        "How can I grow vegetables?"
    ]

    for question in test_questions:

        result = engine.get_response(question)

        print("\nUser:", question)
        print("Assistant:", result["answer"])
        print("Confidence:", result["confidence"])
        print("Category:", result["category"])
