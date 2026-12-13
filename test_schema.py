from chains.schemas import MatchReport

sample_report = {
    "match_summary": "A competitive football match.",
    "home_team": "Argentina",
    "away_team": "France",

    "home_stats": {
        "goals": 3,
        "shots": 10,
        "xg": 2.5
    },

    "away_stats": {
        "goals": 3,
        "shots": 8,
        "xg": 1.8
    },

    "key_insights": [
        "Argentina recorded more shots.",
        "Both teams scored three goals."
    ],

    "conclusion": "The match was closely contested."
}

report = MatchReport.model_validate(sample_report)

print(report)
print(report.model_dump_json(indent=4))