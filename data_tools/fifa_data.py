from pathlib import Path
import pandas as pd


DATA_PATH = Path("data/raw/players_22.csv")


def load_fifa_data():

    if not DATA_PATH.is_file():
        raise FileNotFoundError(
            "FIFA dataset was not found."
        )

    df = pd.read_csv(DATA_PATH, low_memory=False)

    return df