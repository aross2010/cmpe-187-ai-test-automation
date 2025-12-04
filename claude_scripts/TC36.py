grades = {
    "alice": {"math": 90, "cs": 95},
    "bob":   {"math": 78, "cs": 82},
    "cara":  {"math": 88, "cs": 90}
}

grades["bob"]["cs"] = 90
grades["alice"]["physics"] = 85

print(grades)