def calculate_shot_accuracy(shots_on_target, total_shots):

    if total_shots == 0:
        return 0.0

    return round(
        (shots_on_target / total_shots) * 100,
        2
    )


def calculate_goal_difference(home_goals, away_goals):

    return home_goals - away_goals


def calculate_xg_difference(home_xg, away_xg):

    return round(home_xg - away_xg, 2)