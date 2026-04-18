# ============================================================
#  features.py — Turns raw match data into model-ready stats
# ============================================================

import pandas as pd
from config import ROLLING_WINDOW, FEATURES


# ---- 1. Add Result Column ----

def add_result_column(df):
    """
    Converts scoreline into a result label for each match.
    H = Home Win = 2
    D = Draw     = 1
    A = Away Win = 0
    """
    def get_result(row):
        if row["home_score"] > row["away_score"]:
            return 2   # Home win
        elif row["home_score"] == row["away_score"]:
            return 1   # Draw
        else:
            return 0   # Away win

    df["result"] = df.apply(get_result, axis=1)
    return df


# ---- 2. Add Rolling Goals ----

def add_rolling_goals(df):
    """
    For each match, calculates each team's average goals
    scored and conceded over their last ROLLING_WINDOW games.

    .shift(1) makes sure we only use PAST games, not the current one.
    min_periods=1 means we still calculate even if a team has fewer
    than ROLLING_WINDOW games played so far.
    """
    df = df.sort_values("date").reset_index(drop=True)

    # Home team rolling goals
    df["H_avg_goals"] = (
        df.groupby("home_team")["home_score"]
          .transform(lambda x: x.shift(1).rolling(ROLLING_WINDOW, min_periods=1).mean())
    )
    df["H_avg_conceded"] = (
        df.groupby("home_team")["away_score"]
          .transform(lambda x: x.shift(1).rolling(ROLLING_WINDOW, min_periods=1).mean())
    )

    # Away team rolling goals
    df["A_avg_goals"] = (
        df.groupby("away_team")["away_score"]
          .transform(lambda x: x.shift(1).rolling(ROLLING_WINDOW, min_periods=1).mean())
    )
    df["A_avg_conceded"] = (
        df.groupby("away_team")["home_score"]
          .transform(lambda x: x.shift(1).rolling(ROLLING_WINDOW, min_periods=1).mean())
    )

    return df


# ---- 3. Add Rolling Form ----

def add_rolling_form(df):
    """
    Calculates average points per game over last ROLLING_WINDOW games.
    Win = 3 points, Draw = 1 point, Loss = 0 points.
    """
    # Points earned by home and away team in each match
    df["H_points"] = df["result"].map({2: 3, 1: 1, 0: 0})
    df["A_points"] = df["result"].map({2: 0, 1: 1, 0: 3})

    df["H_avg_points"] = (
        df.groupby("home_team")["H_points"]
          .transform(lambda x: x.shift(1).rolling(ROLLING_WINDOW, min_periods=1).mean())
    )
    df["A_avg_points"] = (
        df.groupby("away_team")["A_points"]
          .transform(lambda x: x.shift(1).rolling(ROLLING_WINDOW, min_periods=1).mean())
    )

    return df


# ---- 4. Add Rolling Shots ----

def add_rolling_shots(df):
    """
    Calculates rolling average shots on target.
    Expects columns 'home_shots' and 'away_shots' in the DataFrame.
    If not present, skips gracefully.
    """
    if "home_shots" not in df.columns or "away_shots" not in df.columns:
        print("⚠️  Shots columns not found — skipping rolling shots.")
        return df

    df["H_avg_shots"] = (
        df.groupby("home_team")["home_shots"]
          .transform(lambda x: x.shift(1).rolling(ROLLING_WINDOW, min_periods=1).mean())
    )
    df["A_avg_shots"] = (
        df.groupby("away_team")["away_shots"]
          .transform(lambda x: x.shift(1).rolling(ROLLING_WINDOW, min_periods=1).mean())
    )

    return df


# ---- 5. Add Home/Away Specific Form ----

def add_home_away_form(df):
    """
    Calculates form separately for home and away games.
    A team might look average overall but be strong at home —
    this captures that difference.
    """
    df["H_home_form"] = (
        df.groupby("home_team")["H_points"]
          .transform(lambda x: x.shift(1).rolling(ROLLING_WINDOW, min_periods=1).mean())
    )
    df["A_away_form"] = (
        df.groupby("away_team")["A_points"]
          .transform(lambda x: x.shift(1).rolling(ROLLING_WINDOW, min_periods=1).mean())
    )

    return df


# ---- 6. Master Function ----

def build_features(df):
    """
    Runs all feature engineering steps in order.
    Call this function from main.py — it handles everything.
    """
    print("⚙️  Building features...")

    df = add_result_column(df)
    print("   ✅ Result column added")

    df = add_rolling_goals(df)
    print("   ✅ Rolling goals added")

    df = add_rolling_form(df)
    print("   ✅ Rolling form added")

    df = add_rolling_shots(df)
    print("   ✅ Rolling shots added")

    df = add_home_away_form(df)
    print("   ✅ Home/away form added")

    # Drop rows where rolling stats couldn't be calculated
    existing_features = [f for f in FEATURES if f in df.columns]
    df = df.dropna(subset=existing_features)
    print(f"   ✅ Dropped NaN rows — {len(df)} matches ready for training")

    return df
