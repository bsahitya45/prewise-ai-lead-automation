
import os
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
OUTPUT_DIR = ROOT / "evaluation"

LABELS = ["HOT", "WARM", "COLD"]


def evaluate_prompt(version, df):
    """Evaluate one prompt version on the complete dataset."""

    os.environ["EXTRACTION_PROMPT_VERSION"] = version

    results = []

    print(f"\n{'=' * 50}")
    print(f"Evaluating prompt: {version.upper()}")
    print(f"{'=' * 50}")

    for _, row in df.iterrows():
        lead_id = str(row["lead_id"])
        message = row["message"]

        try:
            extraction = extract_lead_information(message)
            score = score_lead(extraction, message)
            routing = route_lead(score, message)

            results.append({
                "lead_id": lead_id,
                "prompt_version": version,
                "expected_temperature": row["expected_temperature"],
                "predicted_temperature": score.lead_temperature.value,
                "expected_route": row["expected_route"],
                "predicted_route": routing.action.name,
                "score": score.score,
                "confidence": score.confidence,
                "extraction_confidence": extraction.extraction_confidence,
                "human_review": score.human_review,
                "status": "SUCCESS",
                "error": "",
            })

            logger.info("%s completed using %s", lead_id, version)

        except Exception as exc:
            logger.exception(
                "Evaluation failed for %s using %s",
                lead_id,
                version,
            )

            results.append({
                "lead_id": lead_id,
                "prompt_version": version,
                "expected_temperature": row["expected_temperature"],
                "predicted_temperature": "ERROR",
                "expected_route": row["expected_route"],
                "predicted_route": "ERROR",
                "score": None,
                "confidence": None,
                "extraction_confidence": None,
                "human_review": None,
                "status": "FAILED",
                "error": str(exc),
            })

    results_df = pd.DataFrame(results)

    output_file = OUTPUT_DIR / f"prompt_{version}_results.csv"
    results_df.to_csv(output_file, index=False)

    successful = results_df[results_df["status"] == "SUCCESS"]

    print(f"\nPrompt: {version.upper()}")
    print("Total leads:", len(df))
    print("Successful:", len(successful))
    print("Failed:", len(df) - len(successful))

    if successful.empty:
        print("No successful predictions.")
        return results_df

    print(
        "Classification accuracy:",
        round(
            accuracy_score(
                successful["expected_temperature"],
                successful["predicted_temperature"],
            ),
            3,
        ),
    )

    print("\nClassification report:")
    print(
        classification_report(
            successful["expected_temperature"],
            successful["predicted_temperature"],
            labels=LABELS,
            zero_division=0,
        )
    )

    print("Confusion matrix:")
    print(
        confusion_matrix(
            successful["expected_temperature"],
            successful["predicted_temperature"],
            labels=LABELS,
        )
    )

    print(
        "\nRouting accuracy:",
        round(
            accuracy_score(
                successful["expected_route"],
                successful["predicted_route"],
            ),
            3,
        ),
    )

    print(
        "Average extraction confidence:",
        round(successful["extraction_confidence"].mean(), 3),
    )

    print("Saved to:", output_file)

    return results_df


def main():
    df = pd.read_csv(INPUT_FILE)

    print("Prompt comparison started.")
    print("Dataset size:", len(df))

    v1_results = evaluate_prompt("v1", df)
    v2_results = evaluate_prompt("v2", df)

    summary = []

    for version, results in [
        ("v1", v1_results),
        ("v2", v2_results),
    ]:
        successful = results[results["status"] == "SUCCESS"]

        summary.append({
            "prompt_version": version,
            "total_leads": len(df),
            "successful": len(successful),
            "failed": len(df) - len(successful),
            "classification_accuracy": (
                accuracy_score(
                    successful["expected_temperature"],
                    successful["predicted_temperature"],
                )
                if not successful.empty else None
            ),
            "routing_accuracy": (
                accuracy_score(
                    successful["expected_route"],
                    successful["predicted_route"],
                )
                if not successful.empty else None
            ),
            "average_extraction_confidence": (
                successful["extraction_confidence"].mean()
                if not successful.empty else None
            ),
        })

    summary_df = pd.DataFrame(summary)

    summary_file = OUTPUT_DIR / "prompt_comparison_summary.csv"
    summary_df.to_csv(summary_file, index=False)

    print("\n========== FINAL PROMPT COMPARISON ==========")
    print(summary_df.to_string(index=False))
    print("\nComparison saved to:", summary_file)


if __name__ == "__main__":
    main()
