config = {
    "dev": {
        "database": {"host": "localhost", "port": 5432},
        "features": {"debug": True, "beta": True}
    },
    "prod": {
        "database": {"host": "db.example.com", "port": 5432},
        "features": {"debug": False, "beta": False}
    }
}

config["dev"]["features"]["beta"] = False
config["prod"]["database"]["host"] = "prod-db.example.com"
config["staging"] = {
    "database": {"host": "localhost", "port": 5432},
    "features": {"debug": False, "beta": False}
}

print(config)