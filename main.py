
from cache import load_data
from features import build_features
from model import load_model,train_model, predict_match

def main():
    # Step 1 — load data
    df = load_data()

    # Step 2 — build features
    df = build_features(df)

    # Step 3 — load or train model
    model = load_model()
    if model is None:
        train_model(df)

    # Step 4 — predict upcoming fixtures
    predict_match("Arsenal FC", "Chelsea FC", model, df)

if __name__ == "__main__":
    main()