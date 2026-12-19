import requests
import json

from pathlib import Path
from collections import Counter

from chains.report_generator import generate_report
from chains.evaluation import evaluate_report
from chains.structured_report import (
    generate_structured_report,
    save_report_json
)
from chains.statistics_validator import (
    validate_match_statistics
)

BASE_URL = (
    "https://raw.githubusercontent.com/"
    "statsbomb/open-data/master/data"
)

DATA_DIR = Path("data/raw")
DATA_DIR.mkdir(parents=True, exist_ok=True)


def download_json(url, filename):
    response = requests.get(url, timeout=30)
    response.raise_for_status()

    data = response.json()

    file_path = DATA_DIR / filename

    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)

    return data


def get_match():
    competitions = download_json(
        f"{BASE_URL}/competitions.json",
        "competitions.json"
    )

    world_cup = next(
        item for item in competitions
        if item["competition_name"] == "FIFA World Cup"
        and "2022" in item["season_name"]
    )

    competition_id = world_cup["competition_id"]
    season_id = world_cup["season_id"]

    matches = download_json(
        f"{BASE_URL}/matches/{competition_id}/{season_id}.json",
        "matches.json"
    )

    # Find Argentina vs France in the selected tournament.
    match = next(
        item for item in matches
        if item["home_team"]["home_team_name"] == "Argentina"
        and item["away_team"]["away_team_name"] == "France"
    )

    print("Selected match:")
    print(
        match["home_team"]["home_team_name"],
        "vs",
        match["away_team"]["away_team_name"]
    )

    return match


def extract_statistics(match):
    match_id = match["match_id"]

    events = download_json(
        f"{BASE_URL}/events/{match_id}.json",
        "events.json"
    )

    home = match["home_team"]["home_team_name"]
    away = match["away_team"]["away_team_name"]

    stats = {
        home: {
            "goals": match["home_score"],
            "shots": 0,
            "xg": 0.0,
            "on_ball_events": 0
        },
        away: {
            "goals": match["away_score"],
            "shots": 0,
            "xg": 0.0,
            "on_ball_events": 0
        }
    }

    possession_counts = Counter()

    on_ball_types = {
        "Pass",
        "Carry",
        "Dribble",
        "Shot",
        "Ball Receipt*"
    }

    for event in events:
        event_type = (event.get("type") or {}).get("name")
        team = (event.get("team") or {}).get("name")
        possession_team = (
            (event.get("possession_team") or {}).get("name")
        )

        # Count shots and add their expected goals (xG).
        if event_type == "Shot" and team in stats:
            stats[team]["shots"] += 1

            shot_data = event.get("shot") or {}
            xg = shot_data.get("statsbomb_xg") or 0

            stats[team]["xg"] += xg

        # Count selected on-ball events by possession team.
        if (
            event_type in on_ball_types
            and possession_team in stats
        ):
            possession_counts[possession_team] += 1

    total_events = sum(possession_counts.values())

    for team in stats:
        stats[team]["xg"] = round(stats[team]["xg"], 2)

        count = possession_counts[team]

        stats[team]["on_ball_event_share"] = (
            round(count / total_events * 100, 1)
            if total_events
            else 0
        )

        stats[team]["on_ball_events"] = count

    return stats


def main():
    print("=" * 55)
    print("       FOOTBALL ANALYTICS COPILOT")
    print("=" * 55)

    match = get_match()
    stats = extract_statistics(match)

    home = match["home_team"]["home_team_name"]
    away = match["away_team"]["away_team_name"]

    # FIX: Map team names to the validator's expected keys.
    validation = validate_match_statistics({
        side: stats[team]
        for side, team in (("home", home), ("away", away))
        if team in stats
    })

    # Stop if statistics are invalid.
    if not validation["valid"]:
        print("Statistics validation failed:")

        for error in validation["errors"]:
            print(error)

        return

    print("Statistics successfully validated!")

    print("\nAVAILABLE REPORT TYPES")
    print("1. Journalist Report")
    print("2. Tactical Analyst Report")
    print("3. Match Commentary")
    print("4. Structured JSON Report")

    choice = input("\nSelect report type: ").strip()

    # Structured report option.
    if choice == "4":
        report = generate_structured_report(
            home,
            away,
            stats
        )

        print("\nStructured JSON Report:")
        print(report.model_dump_json(indent=4))

        save_report_json(report)
        return

    # Text report options.
    report_options = {
        "1": "journalist",
        "2": "tactical",
        "3": "commentary"
    }

    report_type = report_options.get(choice)

    if not report_type:
        print("Invalid selection!")
        return

    print("\nGenerating report...")

    report = generate_report(
        home,
        away,
        stats,
        report_type
    )

    evaluate_report(report)

    print("\n" + "=" * 55)
    print(report)
    print("=" * 55)


if __name__ == "__main__":
    main()