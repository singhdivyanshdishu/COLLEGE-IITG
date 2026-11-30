import heapq
import random
import time
import matplotlib.pyplot as plt


# Hash Map
# Candidate ID -> Candidate Information
candidates = {}

# Max-Heap using negative score
# (-score, candidate_id, version)
priority_heap = []


# ---------------------------------------------------------
# ADD CANDIDATE
# ---------------------------------------------------------

def add_candidate(candidate_id, name, position, score):

    if candidate_id in candidates:
        return False

    candidates[candidate_id] = {
        "name": name,
        "position": position,
        "score": score,
        "version": 0
    }

    heapq.heappush(
        priority_heap,
        (-score, candidate_id, 0)
    )

    return True


# ---------------------------------------------------------
# SEARCH CANDIDATE
# ---------------------------------------------------------

def search_candidate(candidate_id):

    return candidates.get(candidate_id)


# ---------------------------------------------------------
# UPDATE CANDIDATE
# ---------------------------------------------------------

def update_candidate(
    candidate_id,
    name=None,
    position=None,
    score=None
):

    if candidate_id not in candidates:
        return False

    candidate = candidates[candidate_id]

    if name is not None:
        candidate["name"] = name

    if position is not None:
        candidate["position"] = position

    if score is not None:

        candidate["score"] = score

        # Increase version to invalidate old heap entry
        candidate["version"] += 1

        heapq.heappush(
            priority_heap,
            (
                -score,
                candidate_id,
                candidate["version"]
            )
        )

    return True


# ---------------------------------------------------------
# CLEAN INVALID HEAP ENTRIES
# ---------------------------------------------------------

def clean_heap():

    while priority_heap:

        negative_score, candidate_id, version = priority_heap[0]

        candidate = candidates.get(candidate_id)

        # Candidate does not exist
        if candidate is None:
            heapq.heappop(priority_heap)
            continue

        # Old heap entry
        if candidate["version"] != version:
            heapq.heappop(priority_heap)
            continue

        # Old score
        if candidate["score"] != -negative_score:
            heapq.heappop(priority_heap)
            continue

        break


# ---------------------------------------------------------
# HIGHEST PRIORITY CANDIDATE
# ---------------------------------------------------------

def highest_priority_candidate():

    clean_heap()

    if not priority_heap:
        return None

    negative_score, candidate_id, version = priority_heap[0]

    return candidates[candidate_id]


# ---------------------------------------------------------
# MERGE SORT
# ---------------------------------------------------------

def merge_sort(candidate_list):

    if len(candidate_list) <= 1:
        return candidate_list

    mid = len(candidate_list) // 2

    left = merge_sort(candidate_list[:mid])
    right = merge_sort(candidate_list[mid:])

    return merge(left, right)


def merge(left, right):

    result = []

    i = 0
    j = 0

    while i < len(left) and j < len(right):

        # Sort in descending order of score
        if left[i]["score"] >= right[j]["score"]:

            result.append(left[i])
            i += 1

        else:

            result.append(right[j])
            j += 1

    while i < len(left):

        result.append(left[i])
        i += 1

    while j < len(right):

        result.append(right[j])
        j += 1

    return result


# ---------------------------------------------------------
# GENERATE CANDIDATES
# ---------------------------------------------------------

def generate_candidates(n):

    candidates.clear()
    priority_heap.clear()

    positions = [
        "Software Engineer",
        "Data Scientist",
        "Data Analyst",
        "Backend Developer",
        "ML Engineer"
    ]

    for i in range(1, n + 1):

        candidate_id = f"C{i:05d}"
        name = f"Candidate_{i}"
        position = random.choice(positions)
        score = random.randint(1, 100)

        add_candidate(
            candidate_id,
            name,
            position,
            score
        )


# ---------------------------------------------------------
# MEASURE OPERATIONS
# ---------------------------------------------------------

def measure_operations(n):

    print("\n========================================")
    print("Number of Candidates:", n)
    print("========================================")

    # -----------------------------------------
    # Generate candidates
    # -----------------------------------------

    start = time.perf_counter()

    generate_candidates(n)

    end = time.perf_counter()

    generation_time = end - start

    print(
        "Generation Time:",
        f"{generation_time:.8f}",
        "seconds"
    )

    # -----------------------------------------
    # ADD
    # -----------------------------------------

    candidate_id = f"NEW{n}"

    start = time.perf_counter()

    add_candidate(
        candidate_id,
        "New Candidate",
        "Software Engineer",
        85
    )

    end = time.perf_counter()

    add_time = end - start

    print(
        "ADD Time:",
        f"{add_time:.8f}",
        "seconds"
    )

    # -----------------------------------------
    # SEARCH
    # -----------------------------------------

    search_id = f"C{n // 2:05d}"

    start = time.perf_counter()

    result = search_candidate(search_id)

    end = time.perf_counter()

    search_time = end - start

    print(
        "SEARCH Time:",
        f"{search_time:.8f}",
        "seconds"
    )

    # -----------------------------------------
    # UPDATE
    # -----------------------------------------

    update_id = f"C{n // 2:05d}"

    start = time.perf_counter()

    update_candidate(
        update_id,
        score=95
    )

    end = time.perf_counter()

    update_time = end - start

    print(
        "UPDATE Time:",
        f"{update_time:.8f}",
        "seconds"
    )

    # -----------------------------------------
    # HIGHEST PRIORITY
    # -----------------------------------------

    start = time.perf_counter()

    highest = highest_priority_candidate()

    end = time.perf_counter()

    highest_time = end - start

    print(
        "HIGHEST PRIORITY Time:",
        f"{highest_time:.8f}",
        "seconds"
    )

    if highest:

        print(
            "Highest Priority Candidate:",
            highest["name"],
            "| Score:",
            highest["score"]
        )

    # -----------------------------------------
    # MERGE SORT
    # -----------------------------------------

    start = time.perf_counter()

    sorted_candidates = merge_sort(
        list(candidates.values())
    )

    end = time.perf_counter()

    sort_time = end - start

    print(
        "SORT Time:",
        f"{sort_time:.8f}",
        "seconds"
    )

    # -----------------------------------------
    # TOP 5
    # -----------------------------------------

    print("\nTop 5 Candidates:")

    for candidate in sorted_candidates[:5]:

        print(
            candidate["name"],
            "|",
            candidate["position"],
            "| Score:",
            candidate["score"]
        )

    return {
        "n": n,
        "generation": generation_time,
        "add": add_time,
        "search": search_time,
        "update": update_time,
        "highest": highest_time,
        "sort": sort_time
    }


# =========================================================
# MAIN PROGRAM
# =========================================================

sizes = [100, 1000, 10000]

results = []

print(
    "===== Online Job Recruitment Management System ====="
)


for n in sizes:

    result = measure_operations(n)

    results.append(result)


# =========================================================
# PERFORMANCE SUMMARY
# =========================================================

print("\n\n===== PERFORMANCE SUMMARY =====")

print(
    f"{'Candidates':<12}"
    f"{'Generation':<15}"
    f"{'ADD':<14}"
    f"{'SEARCH':<14}"
    f"{'UPDATE':<14}"
    f"{'HIGHEST':<14}"
    f"{'SORT':<14}"
)


for result in results:

    print(
        f"{result['n']:<12}"
        f"{result['generation']:<15.8f}"
        f"{result['add']:<14.8f}"
        f"{result['search']:<14.8f}"
        f"{result['update']:<14.8f}"
        f"{result['highest']:<14.8f}"
        f"{result['sort']:<14.8f}"
    )


# =========================================================
# PREPARE DATA FOR GRAPHS
# =========================================================

n_values = [
    result["n"]
    for result in results
]

generation_times = [
    result["generation"]
    for result in results
]

add_times = [
    result["add"]
    for result in results
]

search_times = [
    result["search"]
    for result in results
]

update_times = [
    result["update"]
    for result in results
]

highest_times = [
    result["highest"]
    for result in results
]

sort_times = [
    result["sort"]
    for result in results
]


# =========================================================
# GRAPH 1
# Execution Time of Major Operations
# =========================================================

plt.figure(figsize=(9, 6))

plt.plot(
    n_values,
    add_times,
    marker="o",
    label="ADD"
)

plt.plot(
    n_values,
    search_times,
    marker="o",
    label="SEARCH"
)

plt.plot(
    n_values,
    update_times,
    marker="o",
    label="UPDATE"
)

plt.plot(
    n_values,
    highest_times,
    marker="o",
    label="HIGHEST PRIORITY"
)

plt.plot(
    n_values,
    sort_times,
    marker="o",
    label="SORT"
)

plt.xlabel("Number of Candidates")
plt.ylabel("Execution Time (seconds)")
plt.title("Execution Time of Major Operations")

# Log scale makes both microsecond and millisecond
# operations visible
plt.yscale("log")

plt.legend()
plt.grid(True)

plt.tight_layout()

plt.savefig(
    "major_operations_execution_time.png",
    dpi=300
)

plt.show()


# =========================================================
# GRAPH 2
# Merge Sort Execution Time
# =========================================================

plt.figure(figsize=(8, 5))

plt.plot(
    n_values,
    sort_times,
    marker="o"
)

plt.xlabel("Number of Candidates")
plt.ylabel("Sorting Time (seconds)")
plt.title(
    "Merge Sort Execution Time vs Number of Candidates"
)

plt.grid(True)

plt.tight_layout()

plt.savefig(
    "merge_sort_execution_time.png",
    dpi=300
)

plt.show()


# =========================================================
# GRAPH 3
# Candidate Generation Time
# =========================================================

plt.figure(figsize=(8, 5))

plt.plot(
    n_values,
    generation_times,
    marker="o"
)

plt.xlabel("Number of Candidates")
plt.ylabel("Generation Time (seconds)")
plt.title(
    "Candidate Generation Time vs Number of Candidates"
)

plt.grid(True)

plt.tight_layout()

plt.savefig(
    "candidate_generation_time.png",
    dpi=300
)

plt.show()
