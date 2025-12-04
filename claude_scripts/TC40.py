terrain = {
    (0, 0): "grass",
    (0, 1): "water",
    (1, 0): "mountain",
    (1, 1): "forest"
}

key = (1, 0)
if key in terrain:
    print(f"exists: {terrain[key]}")
else:
    print("does not exist")