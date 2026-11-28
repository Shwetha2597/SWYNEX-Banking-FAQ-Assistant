
import pandas as pd
import re
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


# STEP 1: Load the banking FAQ dataset

BASE_DIR = Path(__file__).resolve().parent
DATASET_PATH = BASE_DIR / "dataset" / "banking_faq.csv"

faq_data = pd.read_csv(DATASET_PATH)

# Check required columns
required_columns = {"category", "intent", "question", "answer", "keywords"}

if not required_columns.issubset(faq_data.columns):
    raise ValueError("The FAQ dataset is missing required columns.")


# STEP 2: Clean and preprocess text

def preprocess_text(text):
    text = str(text).lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


# STEP 3: Prepare FAQ questions and keywords

faq_data["combined_text"] = (
    faq_data["question"].fillna("").astype(str)
    + " "
    + faq_data["keywords"].fillna("").astype(str)
)

faq_data["processed_text"] = faq_data["combined_text"].apply(
    preprocess_text
)


# STEP 4: Convert text into TF-IDF vectors

vectorizer = TfidfVectorizer(
    ngram_range=(1, 2),
    stop_words="english"
)

faq_vectors = vectorizer.fit_transform(
    faq_data["processed_text"]
)


# STEP 5: Find the best matching answer

def get_response(user_question):

    cleaned_question = preprocess_text(user_question)

    if not cleaned_question:
        return {
            "answer": "Please enter a banking question.",
            "confidence": 0.0,
            "category": "General",
            "intent": "empty_question"
        }

    question_vector = vectorizer.transform([cleaned_question])

    similarities = cosine_similarity(
        question_vector,
        faq_vectors
    ).flatten()

    best_match_index = similarities.argmax()
    confidence = float(similarities[best_match_index])

    # STEP 6: Confidence threshold and fallback

    if confidence < 0.20:
        return {
            "answer": (
                "Sorry, I couldn't find a relevant answer. "
                "Please try asking a different banking question "
                "or contact your bank's official support."
            ),
            "confidence": confidence,
            "category": "General",
            "intent": "unknown"
        }

    matched_faq = faq_data.iloc[best_match_index]

    return {
        "answer": matched_faq["answer"],
        "confidence": confidence,
        "category": matched_faq["category"],
        "intent": matched_faq["intent"]
    }


# STEP 7: Run chatbot in the terminal

if __name__ == "__main__":

    print("\n===================================")
    print("   SWYNEX BANKING FAQ ASSISTANT")
    print("===================================")
    print("Ask me any banking question!")
    print("Type 'exit' to stop.\n")

    while True:

        user_input = input("You: ")

        if user_input.lower().strip() == "exit":
            print("Assistant: Thank you for using SWYNEX!")
            break

        result = get_response(user_input)

        print("\nAssistant:", result["answer"])
        print("Category:", result["category"])
        print("Intent:", result["intent"])
        print("Confidence:", round(result["confidence"], 2))
        print("-----------------------------------\n")
