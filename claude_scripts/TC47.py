from collections import defaultdict

logs = [
    ("alice", "login"),
    ("alice", "click"),
    ("bob", "login"),
    ("alice", "login"),
    ("bob", "logout"),
    ("alice", "click")
]

counts = defaultdict(lambda: defaultdict(int))

for user, action in logs:
    counts[user][action] += 1

result = {user: dict(actions) for user, actions in counts.items()}

print(result)