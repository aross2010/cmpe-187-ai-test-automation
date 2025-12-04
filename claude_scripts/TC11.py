def heapify(arr, n, i):
    largest = i
    left = 2 * i + 1
    right = 2 * i + 2
    
    if left < n and arr[left] > arr[largest]:
        largest = left
    
    if right < n and arr[right] > arr[largest]:
        largest = right
    
    if largest != i:
        arr[i], arr[largest] = arr[largest], arr[i]
        heapify(arr, n, largest)

def heap_sort(arr):
    n = len(arr)
    
    for i in range(n // 2 - 1, -1, -1):
        heapify(arr, n, i)
    
    for i in range(n - 1, 0, -1):
        arr[0], arr[i] = arr[i], arr[0]
        heapify(arr, i, 0)
    
    return arr

lst = [120, -55, 33, 87, -4, 12, 998, 45, 88, 77, 201, -300, 540, 22, 17, 19, 66, 81, -90, 13, 54, 29, 41, 5, 2, 1, -1, 304, 76, 50, 47, 32, 11, 10, 600, 599, -250, -249, 321, 400, 401, 402, 403, 67, 68, 69, 140, 141, 142, 143, -77, -76, -75, -74, 345, 346, 347, 348, 349, 350, 351, -999, -1000, 44, 42, 43, 200, 199, 198, 197, 196, 195, 0, 9, 8, 7, 6, -33, -32, -31, 88, 88, 88, 1000, 999, 998, 997, 550, 551, 552, 553, 554, 555, 556, 557, 37, 38, 39, 40, 41, 42, 43, 310, 311, 312, 313, 314, 315, 316, 317, 318, 319, -10, -20, -30, -40, -50, -60, 72, 73, 74, 75, 76, 77, 78, 79, 80, 500, 501, 502, 503, 504, 505, 506, 507, 508, 509]

result = heap_sort(lst)
print(result)