
import re
import pandas as pd

from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class BankingAIEngine:

    def __init__(
        self,
        dataset_path=None,
        confidence_threshold=0.25,
        semantic_threshold=0.35
    ):

        if dataset_path is None:
            dataset_path = (
                Path(__file__).resolve().parents[1]
                / "dataset"
                / "banking_faq.csv"
            )

        self.dataset_path = Path(dataset_path)

        # Initial thresholds; we will calibrate these during evaluation.
        self.confidence_threshold = confidence_threshold
        self.semantic_threshold = semantic_threshold

        self.faq_data = None

        # TF-IDF model
        self.vectorizer = None
        self.faq_vectors = None

        # Sentence Transformers model
        self.semantic_model = None
        self.semantic_vectors = None
        self.semantic_available = False

        self.load_dataset()
        self.load_semantic_model()

    # -------------------------------------------------
    # TEXT PREPROCESSING
    # -------------------------------------------------

    def preprocess(self, text):
        text = str(text).lower()
        text = re.sub(r"[^a-z0-9\s]", " ", text)
        text = re.sub(r"\s+", " ", text).strip()
        return text

    def preprocess_semantic(self, text):
        text = str(text).strip().lower()
        text = re.sub(r"\s+", " ", text)
        return text

    # -------------------------------------------------
    # LOAD FAQ DATASET AND TF-IDF MODEL
    # -------------------------------------------------

    def load_dataset(self):

        if not self.dataset_path.exists():
            raise FileNotFoundError(
                f"Dataset not found: {self.dataset_path}"
            )

        self.faq_data = pd.read_csv(self.dataset_path)

        required_columns = {"category", "question", "answer"}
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

        if "intent" not in self.faq_data.columns:
            self.faq_data["intent"] = None

        self.faq_data["keywords"] = (
            self.faq_data["keywords"].fillna("").astype(str)
        )

        # Search text for TF-IDF
        self.faq_data["search_text"] = (
            self.faq_data["question"].astype(str)
            + " "
            + self.faq_data["keywords"]
        ).apply(self.preprocess)

        # Search text for semantic model
        self.faq_data["semantic_text"] = (
            self.faq_data["question"].astype(str)
            + ". "
            + self.faq_data["keywords"]
        ).apply(self.preprocess_semantic)

        # Build TF-IDF model
        self.vectorizer = TfidfVectorizer(
            ngram_range=(1, 2),
            stop_words="english",
            sublinear_tf=True
        )

        self.faq_vectors = self.vectorizer.fit_transform(
            self.faq_data["search_text"]
        )

        print(
            f"FAQ dataset loaded: {len(self.faq_data)} records"
        )

    # -------------------------------------------------
    # LOAD SENTENCE TRANSFORMER MODEL
    # -------------------------------------------------

    def load_semantic_model(self):

        try:
            from sentence_transformers import SentenceTransformer

            model_name = "sentence-transformers/all-MiniLM-L6-v2"

            print("Loading semantic AI model...")
            print("First-time loading may download model files.")

            self.semantic_model = SentenceTransformer(model_name)

            self.semantic_vectors = self.semantic_model.encode(
                self.faq_data["semantic_text"].tolist(),
                convert_to_numpy=True,
                normalize_embeddings=True,
                show_progress_bar=False
            )

            self.semantic_available = True

            print("Semantic AI model loaded successfully.")

        except Exception as error:

            self.semantic_model = None
            self.semantic_vectors = None
            self.semantic_available = False

            print("Semantic model could not be loaded.")
            print("Reason:", str(error))
            print("TF-IDF will remain available as fallback.")

    # -------------------------------------------------
    # SECURITY QUESTION DETECTION
    # -------------------------------------------------

    
    def is_security_question(self, question):

        sensitive_patterns = [
            # Requests to share confidential information
            r"\b(share|tell|send|give|reveal|disclose|provide)\b.{0,40}\b(otp|one time password|pin|password|cvv)\b",

            # Confidential information followed by a sharing request
            r"\b(otp|one time password|pin|password|cvv)\b.{0,40}\b(share|tell|send|give|reveal|disclose|provide)\b",

            # Someone requesting confidential information
            r"\b(someone|anyone|bank|employee|caller|person)\b.{0,40}\b(asking|asked|requesting|requested)\b.{0,30}\b(otp|one time password|pin|password|cvv)\b",

            # Safety questions about sharing credentials
            r"\b(should i|can i|is it safe to|is it okay to)\b.{0,30}\b(share|tell|send|give|reveal)\b.{0,30}\b(otp|pin|password|cvv)\b"
        ]

        text = self.preprocess(question)

        return any(
            re.search(pattern, text)
            for pattern in sensitive_patterns
        )



    # -------------------------------------------------
    # STANDARD RESPONSE FORMAT
    # -------------------------------------------------

    def make_response(
        self,
        success,
        answer,
        confidence=0.0,
        category="General",
        intent=None,
        matched_question=None,
        model_used="none"
    ):

        return {
            "success": success,
            "answer": answer,
            "confidence": round(float(confidence), 3),
            "category": category,
            "intent": intent,
            "matched_question": matched_question,
            "model_used": model_used
        }

    # -------------------------------------------------
    # TF-IDF SEARCH
    # -------------------------------------------------

    def search_tfidf(self, question):

        processed_question = self.preprocess(question)

        question_vector = self.vectorizer.transform(
            [processed_question]
        )

        similarity_scores = cosine_similarity(
            question_vector,
            self.faq_vectors
        ).flatten()

        best_index = int(similarity_scores.argmax())
        best_score = float(similarity_scores[best_index])

        return best_index, best_score

    # -------------------------------------------------
    # SEMANTIC SEARCH
    # -------------------------------------------------

    def search_semantic(self, question):

        if not self.semantic_available:
            raise RuntimeError(
                "Sentence Transformer model is unavailable."
            )

        question_vector = self.semantic_model.encode(
            [self.preprocess_semantic(question)],
            convert_to_numpy=True,
            normalize_embeddings=True,
            show_progress_bar=False
        )

        # Both vectors are normalized, so dot product gives cosine similarity.
        similarity_scores = (
            self.semantic_vectors @ question_vector[0]
        )

        best_index = int(similarity_scores.argmax())
        best_score = float(similarity_scores[best_index])

        return best_index, best_score

    # -------------------------------------------------
    # GET RESPONSE
    # -------------------------------------------------

    def get_response(self, question, model="auto"):

        if not question or not str(question).strip():
            return self.make_response(
                False,
                "Please enter a banking question."
            )

        if model not in ["auto", "tfidf", "semantic"]:
            return self.make_response(
                False,
                "Invalid model selection. Choose auto, tfidf or semantic."
            )

        # Security rule takes priority over FAQ matching.
        if self.is_security_question(question):
            return self.make_response(
                True,
                (
                    "Never share your OTP, PIN, password or CVV "
                    "with anyone. Banks do not require you to "
                    "disclose these confidential details. "
                    "Use only official banking channels."
                ),
                confidence=1.0,
                category="Security",
                intent="credential_safety",
                model_used="security_rule"
            )

        # Select model
        if model == "auto":
            selected_model = (
                "semantic" if self.semantic_available else "tfidf"
            )
        else:
            selected_model = model

        # Explicit semantic selection should not silently use TF-IDF.
        if selected_model == "semantic" and not self.semantic_available:
            return self.make_response(
                False,
                (
                    "The semantic model is currently unavailable. "
                    "Please try the automatic model or TF-IDF."
                ),
                model_used="semantic_unavailable"
            )

        # Search using selected model
        if selected_model == "semantic":
            best_index, best_score = self.search_semantic(question)
            threshold = self.semantic_threshold

        else:
            best_index, best_score = self.search_tfidf(question)
            threshold = self.confidence_threshold

        # Confidence threshold and safe fallback
        if best_score < threshold:
            return self.make_response(
                False,
                (
                    "I'm sorry, I couldn't find a sufficiently "
                    "relevant answer in my banking knowledge base. "
                    "Please rephrase your question or contact "
                    "your bank through its official support channel."
                ),
                confidence=best_score,
                model_used=selected_model
            )

        matched_row = self.faq_data.iloc[best_index]

        return self.make_response(
            True,
            str(matched_row["answer"]),
            confidence=best_score,
            category=str(matched_row["category"]),
            intent=str(matched_row["intent"])
                if pd.notna(matched_row["intent"])
                else None,
            matched_question=str(matched_row["question"]),
            model_used=selected_model
        )


# -------------------------------------------------
# TEST THE AI ENGINE
# -------------------------------------------------

if __name__ == "__main__":

    engine = BankingAIEngine()

    test_questions = [
    "My UPI money got deducted but payment failed",
    "I lost my ATM card",
    "How do I calculate my loan EMI?",
    "Someone is asking for my OTP",
    "Should I share my OTP?",
    "A bank employee asked me for my PIN.",
    "Is it safe to tell someone my password?",
    "Can I send my CVV to a caller?",
    "How can I grow vegetables?"
]

    print("\n========== SWYNEX AI TEST ==========")

    print(
        "Semantic model available:",
        engine.semantic_available
    )

    for question in test_questions:

        result = engine.get_response(question)

        print("\nUser:", question)
        print("Millie:", result["answer"])
        print("Confidence:", result["confidence"])
        print("Category:", result["category"])
        print("Model used:", result["model_used"])
        print("Success:", result["success"])

    print("\n========== TEST COMPLETED ==========")
