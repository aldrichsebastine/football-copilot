def validate_match_statistics(stats):

    errors = []

    required_teams = ["home", "away"]

    for team in required_teams:

        if team not in stats:
            errors.append(f"Missing {team} team data")
            continue

        team_stats = stats[team]

        required_fields = [
            "goals",
            "shots",
            "xg"
        ]

        for field in required_fields:

            if field not in team_stats:
                errors.append(
                    f"Missing {field} for {team}"
                )

    if errors:
        return {
            "valid": False,
            "errors": errors
        }

    return {
        "valid": True,
        "errors": []
    }