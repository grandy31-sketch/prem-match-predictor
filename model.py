from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
import pandas as pd
from config import FEATURES, TARGET
from features import build_features
import os

def train_model(df):
    # Prepare data
    available_features = [f for f in FEATURES if f in df.columns]
    X = df[available_features]
    y = df[TARGET]

    # Split into train/test
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, shuffle=False)

    # Train model
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)

    # Predict and evaluate
    y_pred = model.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    print(f"Model Accuracy: {acc:.2%}")
    print("Classification Report:")
    print(classification_report(y_test, y_pred))
    # 1. Class distribution
    print(df["result"].value_counts())
    print(df["result"].value_counts(normalize=True))  # shows percentages

    # 2. Feature importance
    importances = pd.Series(
        model.feature_importances_,
        index=available_features
        ).sort_values(ascending=False)
    print(importances)

    # 3. Save the model
    save_model(model)
   
def save_model(model, filename="football_model.pkl"):
    import joblib
    joblib.dump(model, filename)
    print(f"Model saved to {filename}")
def load_model():
    if os.path.exists("football_model.pkl"):
        import joblib
        model = joblib.load("football_model.pkl")
        print("Model loaded from football_model.pkl")
        return model
def predict_match(home_team, away_team, model,df):
        # Step 1 — get last row for each team
    home_row = df[df["home_team"] == home_team].iloc[-1]
    away_row = df[df["away_team"] == away_team].iloc[-1]

    # Step 2 — build input DataFrame
    input_data = pd.DataFrame([{
        "H_avg_goals": home_row["H_avg_goals"],
        "A_avg_goals": away_row["A_avg_goals"],
        "H_avg_points": home_row["H_avg_points"],
        "A_avg_points": away_row["A_avg_points"],
        "H_home_form": home_row["H_home_form"],
        "A_away_form": away_row["A_away_form"],
    }])

    # Step 3 — get probabilities
    probs = model.predict_proba(input_data)[0]

    # Step 4 — print results
    labels = ["Away Win", "Draw", "Home Win"]
    print(f"\n{home_team} vs {away_team}")
    print("-" * 30)
    for label, prob in zip(labels,probs):
        print(f"{label:<12} {prob:.1%}")

