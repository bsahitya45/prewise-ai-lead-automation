
import logging
from pathlib import Path

import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
)

from app.agents.extractor import extract_lead_information
from app.agents.scorer import score_lead
from app.agents.router import route_lead

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

ROOT = Path(__file__).resolve().parent.parent
INPUT_FILE = ROOT / "data" / "evaluation_leads.csv"
OUTPUT_FILE = ROOT / "evaluation" / "evaluation_results.csv"

LABELS = ["HOT", "WARM", "COLD"]

RESULT_COLUMNS = [
    "lead_id",
    "expected_temperature",
    "predicted_temperature",
    "expected_route",
    "predicted_route",
    "score",
    "confidence",
    "human_review",
    "review_signals",
    "extraction_confidence",
    "status",
    "error",
]


def save_results(results_by_id, df):
    """Save results in the original dataset order."""
    ordered_results = []

    for _, row in df.iterrows():
        lead_id = str(row["lead_id"])
        result = results_by_id.get(lead_id)

        if result is not None:
            ordered_results.append(result)

    pd.DataFrame(
        ordered_results,
        columns=RESULT_COLUMNS,
    ).to_csv(OUTPUT_FILE, index=False)


def evaluate_leads():
    df = pd.read_csv(INPUT_FILE)

    # Load existing results so successful leads are not processed again.
    results_by_id = {}

    if OUTPUT_FILE.exists():
        previous = pd.read_csv(OUTPUT_FILE)

        for _, row in previous.iterrows():
            results_by_id[str(row["lead_id"])] = row.to_dict()

        logger.info(
            "Loaded %s previous evaluation results.",
            len(results_by_id),
        )

    for _, row in df.iterrows():
        lead_id = str(row["lead_id"])
        message = row["message"]

        previous_result = results_by_id.get(lead_id)

        # Preserve successful results and retry only failed leads.
        if (
            previous_result is not None
            and previous_result.get("status") == "SUCCESS"
        ):
            logger.info("Skipping already successful lead %s", lead_id)
            continue

        logger.info("Evaluating or retrying %s", lead_id)

        try:
            extraction = extract_lead_information(message)
            score = score_lead(extraction, message)
            routing = route_lead(score, message)

            results_by_id[lead_id] = {
                "lead_id": lead_id,
                "expected_temperature": row["expected_temperature"],
                "predicted_temperature": score.lead_temperature.value,
                "expected_route": row["expected_route"],
                "predicted_route": routing.action.name,
                "score": score.score,
                "confidence": score.confidence,
                "human_review": score.human_review,
                "review_signals": " | ".join(score.signals),
                "extraction_confidence": extraction.extraction_confidence,
                "status": "SUCCESS",
                "error": "",
            }

            logger.info("Successfully evaluated %s", lead_id)

        except Exception as exc:
            logger.exception("Evaluation failed for %s", lead_id)

            results_by_id[lead_id] = {
                "lead_id": lead_id,
                "expected_temperature": row["expected_temperature"],
                "predicted_temperature": "ERROR",
                "expected_route": row["expected_route"],
                "predicted_route": "ERROR",
                "score": None,
                "confidence": None,
                "human_review": None,
                "review_signals": "",
                "extraction_confidence": None,
                "status": "FAILED",
                "error": str(exc),
            }

        # Save after each lead so progress is not lost.
        save_results(results_by_id, df)

    results_df = pd.DataFrame(
        [
            results_by_id[str(row["lead_id"])]
            for _, row in df.iterrows()
            if str(row["lead_id"]) in results_by_id
        ],
        columns=RESULT_COLUMNS,
    )

    successful = results_df[
        results_df["status"] == "SUCCESS"
    ]

    print("\n========== EVALUATION RESULTS ==========")
    print("Total leads:", len(df))
    print("Successful:", len(successful))
    print("Failed:", len(df) - len(successful))

    if successful.empty:
        print("No successful predictions available.")
        return

    y_true = successful["expected_temperature"]
    y_pred = successful["predicted_temperature"]

    print("\nAccuracy:")
    print(round(accuracy_score(y_true, y_pred), 3))

    print("\nClassification Report:")
    print(
        classification_report(
            y_true,
            y_pred,
            labels=LABELS,
            zero_division=0,
        )
    )

    print("Confusion Matrix:")
    print(
        confusion_matrix(
            y_true,
            y_pred,
            labels=LABELS,
        )
    )

    route_accuracy = accuracy_score(
        successful["expected_route"],
        successful["predicted_route"],
    )

    print("\nRouting Accuracy:")
    print(round(route_accuracy, 3))

    print("\nResults saved to:", OUTPUT_FILE)


if __name__ == "__main__":
    evaluate_leads()
