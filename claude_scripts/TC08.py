lst = [5, 1]
shift = 3
n = len(lst)
if n > 0:
    shift = shift % n
    result = lst[shift:] + lst[:shift]
else:
    result = lst
print(result)