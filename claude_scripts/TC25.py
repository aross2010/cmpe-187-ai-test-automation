s = "one,two,three,four"
result = []
current = ""
for char in s:
    if char == ",":
        result.append(current)
        current = ""
    else:
        current += char
result.append(current)
print(result)