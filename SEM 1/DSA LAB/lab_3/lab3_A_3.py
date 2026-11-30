import time
import random

import matplotlib
matplotlib.use('Agg')

import matplotlib.pyplot as plt


# ---------------------------------------------------
# Binary multiplication using divide and conquer
# ---------------------------------------------------

def bin_mul(a, b):

    global count

    # Base case
    if len(a) == 1:
        count += 1
        return int(a) * int(b)

    # Find midpoint
    n = len(a)
    mid = n // 2

    # Divide first operand
    ah = a[:mid]
    al = a[mid:]

    # Divide second operand
    bh = b[:mid]
    bl = b[mid:]

    # Four recursive multiplications
    p1 = bin_mul(ah, bh)
    p2 = bin_mul(ah, bl)
    p3 = bin_mul(al, bh)
    p4 = bin_mul(al, bl)

    # Combine results
    result = (p1 << n) + ((p2 + p3) << mid) + p4

    return result


# ---------------------------------------------------
# Generate random n-bit binary number
# ---------------------------------------------------

def generate_binary(n):
    return '1' + ''.join(random.choice('01') for _ in range(n - 1))


# ---------------------------------------------------
# Input sizes required by the question
# ---------------------------------------------------

sizes = [4, 8, 16, 32]

trials = 5

all_times = []
average_times = []
recursive_counts = []


# ---------------------------------------------------
# Run experiment
# ---------------------------------------------------

for n in sizes:

    times = []
    counts = []

    print("\n-----------------------------")
    print("Input size:", n, "bits")
    print("-----------------------------")

    for i in range(trials):

        # Generate random n-bit numbers
        a = generate_binary(n)
        b = generate_binary(n)

        # Reset recursive multiplication counter
        count = 0

        # Start timer
        start = time.perf_counter()

        # Perform multiplication
        result = bin_mul(a, b)

        # Stop timer
        end = time.perf_counter()

        # Calculate execution time
        execution_time = end - start

        times.append(execution_time)
        counts.append(count)

        print(
            "Trial", i + 1,
            "| Time:", execution_time,
            "seconds",
            "| Recursive multiplications:", count
        )

    # Store all trial times
    all_times.append(times)

    # Calculate average execution time
    avg = sum(times) / trials
    average_times.append(avg)

    # Calculate average recursive multiplication count
    avg_count = sum(counts) / trials
    recursive_counts.append(avg_count)

    print("Average time:", avg, "seconds")
    print("Average recursive multiplications:", avg_count)


# ---------------------------------------------------
# Print final results
# ---------------------------------------------------

print("\n\n========== FINAL RESULTS ==========")

print(
    f"{'Size':<10}"
    f"{'Trial 1':<15}"
    f"{'Trial 2':<15}"
    f"{'Trial 3':<15}"
    f"{'Trial 4':<15}"
    f"{'Trial 5':<15}"
    f"{'Average':<15}"
    f"{'Recursive':<15}"
)

for i in range(len(sizes)):

    print(
        f"{sizes[i]:<10}"
        f"{all_times[i][0]:<15.8f}"
        f"{all_times[i][1]:<15.8f}"
        f"{all_times[i][2]:<15.8f}"
        f"{all_times[i][3]:<15.8f}"
        f"{all_times[i][4]:<15.8f}"
        f"{average_times[i]:<15.8f}"
        f"{recursive_counts[i]:<15.0f}"
    )


# ---------------------------------------------------
# Plot 1: Execution time for five trials
# ---------------------------------------------------

plt.figure(figsize=(10, 6))

for i in range(trials):

    trial_times = [all_times[j][i] for j in range(len(sizes))]

    plt.plot(
        sizes,
        trial_times,
        marker='o',
        label=f'Trial {i + 1}'
    )

plt.xlabel("Input size (bits)")
plt.ylabel("Execution time (seconds)")
plt.title("Execution Time for Each Trial")
plt.xscale("log", base=2)
plt.grid(True)
plt.legend()

plt.savefig(
    "execution_time_trials.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()


# ---------------------------------------------------
# Plot 2: Average execution time
# ---------------------------------------------------

plt.figure(figsize=(10, 6))

plt.plot(
    sizes,
    average_times,
    marker='o',
    linewidth=2
)

plt.xlabel("Input size (bits)")
plt.ylabel("Average execution time (seconds)")
plt.title("Average Execution Time vs Input Size")
plt.xscale("log", base=2)
plt.grid(True)

plt.savefig(
    "average_execution_time.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()


# ---------------------------------------------------
# Completion message
# ---------------------------------------------------

print("\n========== PLOTS SAVED ==========")
print("1. execution_time_trials.png")
print("2. average_execution_time.png")
