from data_tools.security import validate_query
from data_tools.fifa_tools import get_top_players


# Test 1: Normal question
print(validate_query("Show me the top 10 players"))


# Test 2: Empty question
print(validate_query(""))


# Test 3: Long question
long_query = "A" * 600

print(validate_query(long_query))


# Test 4: Invalid input type
print(validate_query(123))


# Test 5: Approved data tool
players = get_top_players(10)

for player in players:
    print(player)