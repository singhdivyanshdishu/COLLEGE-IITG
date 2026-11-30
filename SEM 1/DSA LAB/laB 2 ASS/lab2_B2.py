import random


# Linear Search
def linear_search(arr, target):
    comparisons = 0

    for element in arr:
        comparisons += 1

        if element == target:
            return comparisons

    return comparisons


# Binary Search
def binary_search(arr, target):
    low = 0
    high = len(arr) - 1
    comparisons = 0

    while low <= high:
        mid = (low + high) // 2

        comparisons += 1

        if arr[mid] == target:
            return comparisons

        elif arr[mid] < target:
            low = mid + 1

        else:
            high = mid - 1

    return comparisons


# Test different array sizes
sizes = {
    "Small Array": 20,
    "Medium Array": 1000,
    "Large Array": 10000
}


for name, size in sizes.items():

    # Generate random array
    arr = random.sample(range(1, size * 10 + 1), size)

    # Binary Search requires sorted data
    sorted_arr = sorted(arr)

    # Select 10 target values from the array
    targets = random.sample(arr, 10)

    linear_comparisons = []
    binary_comparisons = []

    for target in targets:

        # Linear Search
        lc = linear_search(arr, target)
        linear_comparisons.append(lc)

        # Binary Search
        bc = binary_search(sorted_arr, target)
        binary_comparisons.append(bc)

    # Calculate statistics
    linear_total = sum(linear_comparisons)
    linear_average = linear_total / 10
    linear_maximum = max(linear_comparisons)

    binary_total = sum(binary_comparisons)
    binary_average = binary_total / 10
    binary_maximum = max(binary_comparisons)

    # Display results
    print("\n" + "=" * 60)
    print(name, f"(n = {size})")
    print("=" * 60)

    print("\nLinear Search")
    print("Total comparisons   :", linear_total)
    print("Average comparisons :", round(linear_average, 2))
    print("Maximum comparisons :", linear_maximum)

    print("\nBinary Search")
    print("Total comparisons   :", binary_total)
    print("Average comparisons :", round(binary_average, 2))
    print("Maximum comparisons :", binary_maximum)
