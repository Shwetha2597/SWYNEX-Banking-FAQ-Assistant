
import time
from statistics import mean

from services.ai_engine import BankingAIEngine


# -------------------------------------------------
# TEST DATA
# -------------------------------------------------

TEST_CASES = [
    {
        "question": "My UPI payment failed but the money was deducted",
        "expected_category": "UPI"
    },
    {
        "question": "I lost my ATM card",
        "expected_category": "Cards"
    },
    {
        "question": "How can I calculate my monthly loan EMI?",
        "expected_category": "Loans"
    },
    {
        "question": "What is the difference between NEFT and RTGS?",
        "expected_category": "Transactions"
    },
    {
        "question": "How can I check my savings account balance?",
        "expected_category": "Accounts"
    },
    {
        "question": "How can I grow vegetables?",
        "expected_category": None
    }
]


# -------------------------------------------------
# MODEL EVALUATION
# -------------------------------------------------

def evaluate_model(engine, model_name):

    print("\n" + "=" * 65)
    print("MODEL:", model_name.upper())
    print("=" * 65)

    correct_matches = 0
    total_known_questions = 0

    correct_rejections = 0
    total_unknown_questions = 0

    response_times = []
    confidence_scores = []

    for test in TEST_CASES:

        question = test["question"]
        expected_category = test["expected_category"]

        start_time = time.perf_counter()

        result = engine.get_response(
            question,
            model=model_name
        )

        end_time = time.perf_counter()

        response_time = end_time - start_time

        response_times.append(response_time)
        confidence_scores.append(result["confidence"])

        # Known banking question
        if expected_category is not None:

            total_known_questions += 1

            is_correct = (
                result["success"]
                and result["category"] == expected_category
            )

            if is_correct:
                correct_matches += 1

            print("\nQuestion:", question)
            print("Expected:", expected_category)
            print("Predicted:", result["category"])
            print("Correct:", is_correct)

        # Unknown question
        else:

            total_unknown_questions += 1

            correctly_rejected = not result["success"]

            if correctly_rejected:
                correct_rejections += 1

            print("\nQuestion:", question)
            print("Expected: Unknown / Reject")
            print("Rejected:", correctly_rejected)

        print("Confidence:", result["confidence"])
        print("Response time:", round(response_time, 4), "seconds")

    # -------------------------------------------------
    # SUMMARY
    # -------------------------------------------------

    category_accuracy = (
        correct_matches / total_known_questions * 100
        if total_known_questions else 0
    )

    rejection_accuracy = (
        correct_rejections / total_unknown_questions * 100
        if total_unknown_questions else 0
    )

    print("\n" + "-" * 65)
    print("EVALUATION SUMMARY:", model_name.upper())
    print("-" * 65)

    print(
        f"Correct category matches: "
        f"{correct_matches}/{total_known_questions}"
    )

    print(
        f"Category matching rate: "
        f"{category_accuracy:.2f}%"
    )

    print(
        f"Correct unknown rejections: "
        f"{correct_rejections}/{total_unknown_questions}"
    )

    print(
        f"Unknown rejection rate: "
        f"{rejection_accuracy:.2f}%"
    )

    print(
        "Average response time:",
        round(mean(response_times), 4),
        "seconds"
    )

    print(
        "Average similarity score:",
        round(mean(confidence_scores), 3)
    )

    return {
        "model": model_name,
        "category_accuracy": category_accuracy,
        "rejection_accuracy": rejection_accuracy,
        "average_response_time": mean(response_times),
        "average_confidence": mean(confidence_scores)
    }


# -------------------------------------------------
# RUN BOTH MODELS
# -------------------------------------------------

if __name__ == "__main__":

    print("\nSWYNEX AI MODEL COMPARISON")
    print("Loading AI engine...")

    engine = BankingAIEngine()

    if not engine.semantic_available:
        print(
            "\nWARNING: Semantic model unavailable. "
            "Check the model installation before comparison."
        )
        raise SystemExit(1)

    tfidf_results = evaluate_model(engine, "tfidf")

    semantic_results = evaluate_model(engine, "semantic")

    # -------------------------------------------------
    # FINAL COMPARISON
    # -------------------------------------------------

    print("\n" + "=" * 65)
    print("FINAL MODEL COMPARISON")
    print("=" * 65)

    print(
        f"{'Metric':<30}"
        f"{'TF-IDF':>15}"
        f"{'Semantic':>18}"
    )

    print("-" * 65)

    metrics = [
        (
            "Category matching rate",
            "category_accuracy",
            "%"
        ),
        (
            "Unknown rejection rate",
            "rejection_accuracy",
            "%"
        ),
        (
            "Average response time",
            "average_response_time",
            " sec"
        ),
        (
            "Average similarity score",
            "average_confidence",
            ""
        )
    ]

    for label, key, suffix in metrics:

        tfidf_value = tfidf_results[key]
        semantic_value = semantic_results[key]

        print(
            f"{label:<30}"
            f"{tfidf_value:>14.3f}{suffix}"
            f"{semantic_value:>17.3f}{suffix}"
        )

    print("\nMODEL COMPARISON COMPLETED.")
