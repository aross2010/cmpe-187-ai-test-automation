data = {
    "alice": 10,
    "bob": 20,
    1: 100,
    2: 200,
    "cara": 30
}

result = {k: v for k, v in data.items() if isinstance(k, str)}
print(result)