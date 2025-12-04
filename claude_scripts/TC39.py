employees = {
    "engineering": {
        "alice": {"salary": 120000, "level": "senior"},
        "bob": {"salary": 115000, "level": "mid"}
    },
    "sales": {
        "cara": {"salary": 100000, "level": "mid"},
        "dan": {"salary": 95000, "level": "junior"}
    }
}

for employee in employees["engineering"]:
    employees["engineering"][employee]["salary"] += 5000

employees["engineering"]["bob"]["level"] = "senior"

employees["sales"]["eve"] = {"salary": 105000, "level": "junior"}

print(employees)