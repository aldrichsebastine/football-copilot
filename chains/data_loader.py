import requests

BASE_URL = (
    "https://raw.githubusercontent.com/"
    "statsbomb/open-data/master/data"
)


def download_json(url):

    response = requests.get(url, timeout=30)

    response.raise_for_status()

    return response.json()


def get_competitions():

    url = f"{BASE_URL}/competitions.json"

    return download_json(url)


def get_seasons(competition_id):

    competitions = get_competitions()

    seasons = [
        item for item in competitions
        if item["competition_id"] == competition_id
    ]

    return seasons


def get_matches(competition_id, season_id):

    url = (
        f"{BASE_URL}/matches/"
        f"{competition_id}/{season_id}.json"
    )

    return download_json(url)


def get_events(match_id):

    url = f"{BASE_URL}/events/{match_id}.json"

    return download_json(url)