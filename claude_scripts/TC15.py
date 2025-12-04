lst = [4, 9, 1]
n = 10
shift = n % len(lst)
result = lst[shift:] + lst[:shift]
print(result)