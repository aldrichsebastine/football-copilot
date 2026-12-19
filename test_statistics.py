from chains.statistics_calculator import (
    calculate_shot_accuracy,
    calculate_goal_difference,
    calculate_xg_difference
)

print("Shot Accuracy:")
print(calculate_shot_accuracy(4, 10))

print("\nGoal Difference:")
print(calculate_goal_difference(3, 2))

print("\nxG Difference:")
print(calculate_xg_difference(2.5, 1.8))