import os
import pandas as pd
from src.schema import schema

RAW_PATH = "data/raw/raw.csv"
LANDING_PATH = "data/landing/landing.csv"

def ingest_static_data():
    os.makedirs("data/raw", exist_ok=True)
    os.makedirs("data/landing", exist_ok=True)

    # ===============================
    # 1️⃣ INGEST SOURCE DATA
    # ===============================
    source_df = pd.read_csv(
        "https://raw.githubusercontent.com/mwaskom/seaborn-data/master/tips.csv"
    )

    # ===============================
    # 2️⃣ MAP TO PIPELINE SCHEMA
    # ===============================
    df = source_df.rename(
        columns={"total_bill": "feature_num", "sex": "feature_cat"}
    )

    df["feature_cat"] = df["feature_cat"].map(
        {"Male": "A", "Female": "B"}
    ).fillna("C")

    df["label"] = (df["tip"] > 3).astype(int)
    df["user_id"] = range(1, len(df) + 1)
    df["event_time"] = "2025-01-01T00:00:00Z"

    df = df[["event_time", "user_id", "feature_num", "feature_cat", "label"]]

    # ===============================
    # 3️⃣ DEMO SWITCH (PASS / FAIL)
    # ===============================
    inject_bad = os.getenv("INJECT_BAD_ROW", "false").lower() == "true"

    if inject_bad:
        # Violates schema on purpose++
        df.loc[0, "user_id"] = 0
        df.loc[1, "feature_num"] = 9999
        df.loc[2, "feature_cat"] = "Z"
        df.loc[3, "label"] = 5

    # ===============================
    # 4️⃣ RAW DATA (ALWAYS WRITTEN)
    # ===============================
    df_raw = df.copy()
    df_raw.to_csv(RAW_PATH, index=False)

    # ===============================
    # 5️⃣ VALIDATION (HARD GATE)
    # ===============================
    try:
     schema.validate(df, lazy=True)
    except Exception as e:
    # Keep message short for demo
     raise RuntimeError(
        "[VALIDATION FAILED] Data contract broken. Raw stored, landing blocked.\n"
        f"{str(e).splitlines()[0]}"
    )


    # ===============================
    # 6️⃣ LANDING DATA (ONLY IF VALID)
    # ===============================
    df_landing = df.copy()
    df_landing.to_csv(LANDING_PATH, index=False)

    return {
        "raw_rows": len(df_raw),
        "landing_rows": len(df_landing),
        "bad_data_injected": inject_bad,
    }
