def mergeArrays(array1, array2):
    # Merging two arrays efficiently
    result = []
    i, j = 0, 0
    while i < len(array1) and j < len(array2):
        if array1[i] < array2[j]:
            result.append(array1[i])
            i += 1
        else:
            result.append(array2[j])
            j += 1
    # Append remaining elements of array1
    while i < len(array1):
        result.append(array1[i])
        i += 1
    # Append remaining elements of array2
    while j < len(array2):
        result.append(array2[j])
        j += 1
    return result