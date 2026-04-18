API_KEY = "your_api_key_here"
BASE_URL = "https://api.football-data.org/v4"
COMPETITION = "PL"
SEASON= 2024
CACHE_FILE = "cache_file_here"
ROLLING_WINDOW = 5
FEATURES = [
    "H_avg_goals", "A_avg_goals",
    "H_avg_points", "A_avg_points",
    "H_avg_shots", "A_avg_shots",
    "H_home_form", "A_away_form",
]
TARGET = "result"  # 2=Home win, 1=Draw, 0=Away win
