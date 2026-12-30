import os
from pathlib import Path

import pandas as pd

from app.agents.extractor import extract_lead_information

ROOT = Path(__file__).resolve().parent.parent
DATA_FILE = ROOT / "data" / "evaluation_leads.csv"

os.environ["EXTRACTION_PROMPT_VERSION"] = "v2"

df = pd.read_csv(DATA_FILE)

for lead_id in ["L003", "L014"]:
    row = df[df["lead_id"] == lead_id].iloc[0]

    print("\n" + "=" * 60)
    print("LEAD:", lead_id)
    print("MESSAGE:", row["message"])
    print("=" * 60)

    extraction = extract_lead_information(row["message"])

    print("\nEXTRACTED INFORMATION:")
    print(extraction.model_dump_json(indent=2))