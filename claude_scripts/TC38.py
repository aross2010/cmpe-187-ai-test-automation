from collections import defaultdict

transactions = [
    ("alice", "2024-01-01", 10),
    ("alice", "2024-01-02", 5),
    ("bob",   "2024-01-01", 7),
    ("alice", "2024-01-01", 3),
    ("bob",   "2024-01-03", 2)
]

amounts = defaultdict(lambda: defaultdict(int))

for user, day, amount in transactions:
    amounts[user][day] += amount

user_totals = {user: sum(days.values()) for user, days in amounts.items()}

print(user_totals)