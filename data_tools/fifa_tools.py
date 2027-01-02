from data_tools.fifa_data import DATA_PATH, load_fifa_data
from pathlib import Path
import pandas as pd

def get_top_players(limit=10):

    # Restrict the number of results
    if not isinstance(limit, int):
        raise ValueError("Limit must be an integer.")

    if not 1 <= limit <= 20:
        raise ValueError("Limit must be between 1 and 20.")

    df = load_fifa_data()

    df = df.rename(columns={
    "short_name": "Name",
    "club_name": "Club",
    "overall": "Overall",
    "potential": "Potential"
    })

    required_columns = [
        "Name",
        "Club",
        "Overall",
        "Potential"
    ]

    for column in required_columns:
        if column not in df.columns:
            raise ValueError(
                f"Missing required column: {column}"
            )

    result = (
        df[required_columns]
        .sort_values(
            by="Overall",
            ascending=False
        )
        .head(limit)
    )

    return result.to_dict(orient="records")