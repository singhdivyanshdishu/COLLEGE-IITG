import heapq

# Max-heap using negative priority
patients = []

# Counter for FIFO ordering when priorities are equal
counter = 0


def add_patient(patient_id, priority):
    global counter

    heapq.heappush(patients, (-priority, counter, patient_id))
    counter += 1

    print("Patient added successfully.")


def serve_patient():
    if not patients:
        print("No patients waiting.")
        return

    priority, order, patient_id = heapq.heappop(patients)

    print("Serving Patient ID:", patient_id)
    print("Priority:", -priority)


def top_patient():
    if not patients:
        print("No patients waiting.")
        return

    priority, order, patient_id = patients[0]

    print("Highest-Priority Patient:")
    print("Patient ID:", patient_id)
    print("Priority:", -priority)


def display_size():
    print("Number of patients waiting:", len(patients))


while True:
    print("\n===== Hospital Emergency Department =====")
    print("1. ADD id priority")
    print("2. SERVE")
    print("3. TOP")
    print("4. SIZE")
    print("5. EXIT")

    choice = input("Enter command: ").strip()

    if choice.startswith("ADD"):
        parts = choice.split()

        if len(parts) != 3:
            print("Invalid ADD command.")
            continue

        patient_id = parts[1]

        try:
            priority = int(parts[2])
        except ValueError:
            print("Priority must be an integer.")
            continue

        add_patient(patient_id, priority)

    elif choice == "SERVE":
        serve_patient()

    elif choice == "TOP":
        top_patient()

    elif choice == "SIZE":
        display_size()

    elif choice == "EXIT":
        print("Exiting program...")
        break

    else:
        print("Invalid command.")
