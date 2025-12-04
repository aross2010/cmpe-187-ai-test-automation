s = "Hello WORLD"
result = ""
for char in s:
    if 'A' <= char <= 'Z':
        result += chr(ord(char) + 32)
    else:
        result += char
print(result)