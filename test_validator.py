from chains.statistics_validator import (
    validate_match_statistics
)

sample_stats = {
    "home": {
        "goals": 3,
        "shots": 10,
        "xg": 2.5
    },

    "away": {
        "goals": 2,
        "shots": 8,
        "xg": 1.8
    }
}

result = validate_match_statistics(sample_stats)

print(result)