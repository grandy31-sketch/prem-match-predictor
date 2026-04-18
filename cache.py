# ============================================================
#  cache.py — Saves and loads match data locally
# ============================================================

import os
import pandas as pd
from config import CACHE_FILE
from fetch_data import fetch_all_results, fetch_new_results

def _save(df):
    df.to_csv(CACHE_FILE, index=False)
def load_data():
    """
    Smart loader:
    - First run  → fetches everything from API, saves to CSV
    - Later runs → loads CSV, fetches only new matches, appends & saves
    """
    if os.path.exists(CACHE_FILE):
        print(f"📂 Cache found: loading {CACHE_FILE}")
        df = pd.read_csv(CACHE_FILE, parse_dates=["date"])

        last_date = df["date"].max()
        print(f"   Last saved match: {last_date.date()}")   

        new_df = fetch_new_results(since_date=last_date)

        if not new_df.empty:
            new_df["date"] = pd.to_datetime(new_df["date"], utc=True)
            df = pd.concat([df, new_df]).drop_duplicates().reset_index(drop=True)
            df = df.sort_values("date").reset_index(drop=True)
            _save(df)
            print(f"   ✅ Cache updated — total matches: {len(df)}")
        else:
            print("   ✅ Cache is already up to date")

    else:
        print("📭 No cache found — fetching full history")
        df = fetch_all_results()

        if df.empty:
            print("❌ No data returned. Check your API key and competition code.")
            return pd.DataFrame()

        df = df.sort_values("date").reset_index(drop=True)
        _save(df)
        print(f"   ✅ Saved {len(df)} matches to {CACHE_FILE}")

    return df



