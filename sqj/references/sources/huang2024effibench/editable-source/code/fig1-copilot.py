def mergeArrays(array1, array2):
    # Manually concatenating the two arrays
    merged_array = []
    for element in array1:
        merged_array.append(element)
    for element in array2:
        merged_array.append(element)

    n = len(merged_array)
    for i in range(n):
        for j in range(0, n-i-1):
            if merged_array[j] > merged_array[j+1]:
                merged_array[j], merged_array[j+1] = merged_array[j+1], merged_array[j]

    return merged_array