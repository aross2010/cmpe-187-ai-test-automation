s = "h3ll0 w0rld 123"
result = ""
for char in s:
    if not (char >= '0' and char <= '9'):
        result += char
print(result)