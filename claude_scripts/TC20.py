s = "A Santa at NASA"
cleaned = s.replace(" ", "").lower()
print(cleaned == cleaned[::-1])