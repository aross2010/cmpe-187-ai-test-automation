scores = {
    "alice": [90, 92, 85],
    "bob": [75, 80, 70],
    "cara": [88, 90, 94]
}

result = {}
for student, score_list in scores.items():
    result[student] = sum(score_list) / len(score_list)

print(result)