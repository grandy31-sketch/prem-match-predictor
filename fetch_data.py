import requests
import pandas as pd
from config import API_KEY, BASE_URL, COMPETITION
import json
import datetime
HEADERS = {"X-Auth-Token": API_KEY}
def fetch_all_results(seasons=[2023, 2024, 2025]):
    """
    Fetch multiple seasons and combine into one DataFrame.
    """
    all_matches = []

    for season in seasons:
        print(f"🌐 Fetching season {season}...")
        url    = f"{BASE_URL}/competitions/{COMPETITION}/matches"
        params = {"season": season, "status": "FINISHED"}

        response = requests.get(url, headers=HEADERS, params=params)
        
        if response.status_code != 200:
            print(f"   ❌ Failed for {season}: {response.status_code}")
            continue
        print(response.json())
        matches = response.json().get("matches", [])
        all_matches.extend(matches)
    df = parse_matches(all_matches)
    print(f"\n📦 Total matches fetched: {len(df)}")
    return df
def fetch_new_results(since_date):
    """
    Fetch only matches played after `since_date`.
    Called on every run after the first to update the cache.
    """
    date_str = since_date.strftime("%Y-%m-%d")
    today    = datetime.date.today().strftime("%Y-%m-%d")
    print(f"🔄 Fetching new matches since {date_str}...")

    url    = f"{BASE_URL}/competitions/{COMPETITION}/matches"
    params = {
        "status":   "FINISHED",
        "dateFrom": date_str,
        "dateTo":   today,
    }

    response = requests.get(url, headers=HEADERS, params=params)

    if response.status_code != 200:
        print(f"❌ API error: {response.status_code} — {response.text}")
        return pd.DataFrame()

    return parse_matches(response.json().get("matches", []))

def parse_matches(matches):
    """
    Parse a list of match dictionaries from Football-Data.org API into a DataFrame.
    """
    parsed_matches = []
    for match in matches:
        parsed_match = {
            "match_id": match["id"],
            "date": match["utcDate"],
            "home_team": match["homeTeam"]["name"],
            "away_team": match["awayTeam"]["name"],
            "home_score": match["score"]["fullTime"]["home"],
            "away_score": match["score"]["fullTime"]["away"],
            "status": match["status"],
            "winner": "home" if match["score"]["winner"] == "HOME_TEAM" else "away" if match["score"]["winner"] == "AWAY_TEAM" else "draw",
            "halfTimeScore": f"{match['score']['halfTime']['home']}-{match['score']['halfTime']['away']}",
            "extraTimeScore": match["score"].get("extraTime") and f"{match['score']['extraTime']['home']}-{match['score']['extraTime']['away']}" or None,
            "penaltiesScore": match["score"].get("penalties") and f"{match['score']['penalties']['home']}-{match['score']['penalties']['away']}" or None
        }
        parsed_matches.append(parsed_match)
    
    df = pd.DataFrame(parsed_matches)
    if not df.empty:
        df["date"] = pd.to_datetime(df["date"], utc=True)
    return df