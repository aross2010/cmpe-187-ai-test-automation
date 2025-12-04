config = {
    "timeout": 30,
    "retries": 5,
    "verbose": True
}

try:
    result = config["host"]
    print(result)
except KeyError:
    print("missing key: host")