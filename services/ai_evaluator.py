
from pathlib import Path
import pandas as pd

from services.ai_engine import BankingAIEngine

ROOT = Path(__file__).resolve().parents[1]
DATASET_PATH = ROOT / "dataset" / "ai_evaluation_cases.csv"
RESULTS_PATH = ROOT / "reports" / "ai_evaluation_results.csv"


def to_bool(value):
    return str(value).strip().lower() in ("true", "1", "yes")


def run_evaluation(engine=None):
    if not DATASET_PATH.exists():
        raise FileNotFoundError(f"Dataset not found: {DATASET_PATH}")

    cases = pd.read_csv(DATASET_PATH, keep_default_na=False)

    required = {
        "case_id", "question", "expected_category",
        "expected_success", "test_type", "model"
    }

    missing = required - set(cases.columns)
    if missing:
        raise ValueError(f"Missing columns: {missing}")

    if engine is None:
        engine = BankingAIEngine()

    results = []

    for _, case in cases.iterrows():
        question = str(case["question"])
        expected_category = str(case["expected_category"]).strip()
        expected_success = to_bool(case["expected_success"])
        test_type = str(case["test_type"])
        model = str(case["model"])

        error = ""

        try:
            response = engine.get_response(question, model=model)

            if not isinstance(response, dict):
                raise TypeError("Invalid AI response format")

            actual_success = bool(response.get("success", False))
            actual_category = str(response.get("category") or "")
            confidence = float(response.get("confidence") or 0)
            answer = str(response.get("answer") or "")
            model_used = str(response.get("model_used") or "unknown")

            category_match = (
                actual_category.casefold() == expected_category.casefold()
                if expected_category else None
            )

            passed = (
                actual_success == expected_success
                and (
                    test_type != "banking_faq"
                    or category_match is True
                )
            )

        except Exception as exc:
            actual_success = False
            actual_category = ""
            confidence = 0.0
            answer = ""
            model_used = "error"
            category_match = False if expected_category else None
            error = str(exc)
            passed = False

        results.append({
            "case_id": case["case_id"],
            "question": question,
            "test_type": test_type,
            "expected_category": expected_category,
            "actual_category": actual_category,
            "expected_success": expected_success,
            "actual_success": actual_success,
            "category_match": category_match,
            "confidence": confidence,
            "model_used": model_used,
            "passed": passed,
            "answer": answer,
            "execution_error": error
        })

    df = pd.DataFrame(results)

    total = len(df)
    passed_count = int(df["passed"].sum())
    failed_count = total - passed_count

    faq_results = df[df["test_type"] == "banking_faq"]

    category_accuracy = (
        faq_results["category_match"].astype(bool).mean() * 100
        if not faq_results.empty else 0
    )

    pass_rate = passed_count / total * 100 if total else 0
    average_confidence = df["confidence"].mean() if total else 0

    RESULTS_PATH.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(RESULTS_PATH, index=False)

    summary = {
        "total_tests": total,
        "passed": passed_count,
        "failed": failed_count,
        "pass_rate": round(pass_rate, 2),
        "category_accuracy": round(category_accuracy, 2),
        "average_confidence": round(average_confidence, 3)
    }

    print("\n===== MILLIE AI EVALUATION =====")
    for key, value in summary.items():
        print(f"{key}: {value}")

    print("\n===== FAILED TESTS =====")
    failed = df[~df["passed"]]

    if failed.empty:
        print("No failed tests.")
    else:
        print(failed[
            ["case_id", "question", "expected_category",
             "actual_category", "execution_error"]
        ].to_string(index=False))

    print(f"\nResults saved to: {RESULTS_PATH}")

    return df, summary


if __name__ == "__main__":
    run_evaluation()
