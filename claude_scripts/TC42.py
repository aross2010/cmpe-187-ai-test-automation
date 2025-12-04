config = {
    "timeout": 30,
    "retries": 5,
    "verbose": True,
    "region": "us-west-1"
}

verbose_value = config.pop("verbose")
config["timeout"] = 60
config["log_level"] = "debug"

print(config)