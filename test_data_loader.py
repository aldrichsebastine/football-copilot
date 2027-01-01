from chains.data_loader import get_competitions

competitions = get_competitions()

print("Available Competitions:")

for competition in competitions[:10]:

    print(
        competition["competition_name"],
        "-",
        competition["season_name"]
    )