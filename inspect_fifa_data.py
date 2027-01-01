import pandas as pd

# Load FIFA dataset
df = pd.read_csv("data/raw/players_22.csv", low_memory=False)

# Display first five players
print("\nFIRST FIVE PLAYERS")
print(df.head())

# Dataset dimensions
print("\nDATASET SHAPE")
print(df.shape)

# Column names
print("\nDATASET COLUMNS")
print(df.columns.tolist())

# Data types
print("\nDATA TYPES")
print(df.dtypes)

# Missing values
print("\nMISSING VALUES")
print(df.isnull().sum().sort_values(ascending=False).head(15))

# Highest-rated players
print("\nTOP 10 PLAYERS")

top_players = (
    df[["short_name", "club_name", "overall", "potential"]]
    .sort_values(by="overall", ascending=False)
    .head(10)
    .rename(columns={
        "short_name": "Name",
        "club_name": "Club",
        "overall": "Overall",
        "potential": "Potential"
    })
)

print(top_players)