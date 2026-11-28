
import os

# -----------------------------------------------------
# Read Processes from File
# -----------------------------------------------------

def read_processes(filename):
    processes = []

    with open(filename, "r", encoding="utf-8") as file:
        for line in file:
            line = line.strip()

            if not line or line.startswith("#"):
                continue

            parts = line.split()

            if len(parts) != 4:
                raise ValueError(f"Invalid input line: {line}")

            name = parts[0]
            arrival = int(parts[1])
            burst = int(parts[2])
            priority = int(parts[3])

            if arrival < 0 or burst <= 0:
                raise ValueError(
                    f"Invalid arrival or burst time: {line}"
                )

            if any(p["name"] == name for p in processes):
                raise ValueError(f"Duplicate process name: {name}")

            processes.append({
                "name": name,
                "arrival": arrival,
                "burst": burst,
                "priority": priority
            })

    if not processes:
        raise ValueError("No processes found in input.txt")

    return processes

# -----------------------------------------------------
# FCFS Scheduling Algorithm
# -----------------------------------------------------

def fcfs(processes):
    ordered = sorted(
        enumerate(processes),
        key=lambda item: (item[1]["arrival"], item[0])
    )

    time = 0
    results = {}
    gantt = []

    for _, p in ordered:
        name = p["name"]
        arrival = p["arrival"]
        burst = p["burst"]

        if time < arrival:
            gantt.append(("IDLE", time, arrival))
            time = arrival

        start = time
        completion = start + burst

        gantt.append((name, start, completion))

        results[name] = {
            "completion": completion,
            "waiting": start - arrival,
            "turnaround": completion - arrival,
            "response": start - arrival
        }

        time = completion

    return results, gantt

# -----------------------------------------------------
# SRTF Scheduling Algorithm
# -----------------------------------------------------

def srtf(processes):
    remaining = {
        p["name"]: p["burst"]
        for p in processes
    }

    first_start = {}
    completion = {}
    gantt = []

    time = 0
    total = len(processes)

    while len(completion) < total:

        ready = [
            p for p in processes
            if p["arrival"] <= time
            and p["name"] not in completion
            and remaining[p["name"]] > 0
        ]

        if not ready:
            next_arrival = min(
                p["arrival"]
                for p in processes
                if p["name"] not in completion
                and p["arrival"] > time
            )

            gantt.append(("IDLE", time, next_arrival))
            time = next_arrival
            continue

        current = min(
            ready,
            key=lambda p: (
                remaining[p["name"]],
                p["arrival"],
                processes.index(p)
            )
        )

        name = current["name"]

        if name not in first_start:
            first_start[name] = time

        future_arrivals = [
            p["arrival"]
            for p in processes
            if p["arrival"] > time
            and p["name"] not in completion
        ]

        next_arrival = min(
            future_arrivals,
            default=float("inf")
        )

        execution = min(
            remaining[name],
            next_arrival - time
        )

        start = time
        time += execution
        remaining[name] -= execution

        if (
            gantt
            and gantt[-1][0] == name
            and gantt[-1][2] == start
        ):
            gantt[-1] = (name, gantt[-1][1], time)
        else:
            gantt.append((name, start, time))

        if remaining[name] == 0:
            completion[name] = time

    results = {}

    for p in processes:
        name = p["name"]
        arrival = p["arrival"]
        burst = p["burst"]

        turnaround = completion[name] - arrival
        waiting = turnaround - burst
        response = first_start[name] - arrival

        results[name] = {
            "completion": completion[name],
            "waiting": waiting,
            "turnaround": turnaround,
            "response": response
        }

    return results, gantt

# -----------------------------------------------------
# Print Gantt Chart
# -----------------------------------------------------

def print_gantt(gantt):
    print("\nGantt Chart:")

    if not gantt:
        print("No data")
        return

    print(" | ".join(
        name for name, start, end in gantt
    ))

    print("Time:")

    print(gantt[0][1], end="")

    for name, start, end in gantt:
        print(f" -> {end}", end="")

    print("\n")

# -----------------------------------------------------
# Print Results
# -----------------------------------------------------

def print_results(title, processes, results, gantt):
    print("\n" + "=" * 65)
    print(title)
    print("=" * 65)

    print_gantt(gantt)

    print(
        f"{'Process':<12}"
        f"{'Waiting':<12}"
        f"{'Turnaround':<15}"
        f"{'Response':<12}"
    )

    print("-" * 51)

    total_waiting = 0
    total_turnaround = 0
    total_response = 0

    for p in processes:
        name = p["name"]
        r = results[name]

        print(
            f"{name:<12}"
            f"{r['waiting']:<12}"
            f"{r['turnaround']:<15}"
            f"{r['response']:<12}"
        )

        total_waiting += r["waiting"]
        total_turnaround += r["turnaround"]
        total_response += r["response"]

    count = len(processes)

    print("-" * 51)

    print(f"Average Waiting Time: {total_waiting / count:.2f}")
    print(f"Average Turnaround Time: {total_turnaround / count:.2f}")
    print(f"Average Response Time: {total_response / count:.2f}")

# -----------------------------------------------------
# Compare Algorithms
# -----------------------------------------------------

def compare_algorithms(fcfs_results, srtf_results, processes):
    count = len(processes)

    fcfs_waiting = sum(
        fcfs_results[p["name"]]["waiting"]
        for p in processes
    ) / count

    srtf_waiting = sum(
        srtf_results[p["name"]]["waiting"]
        for p in processes
    ) / count

    print("\n" + "=" * 65)
    print("ALGORITHMS COMPARISON")
    print("=" * 65)

    print(f"FCFS Average Waiting Time: {fcfs_waiting:.2f}")
    print(f"SRTF Average Waiting Time: {srtf_waiting:.2f}")

    if fcfs_waiting < srtf_waiting:
        print("FCFS has lower average waiting time.")
    elif srtf_waiting < fcfs_waiting:
        print("SRTF has lower average waiting time.")
    else:
        print("Both algorithms have equal average waiting time.")

# -----------------------------------------------------
# Main Program
# -----------------------------------------------------

def main():
    print("=" * 65)
    print("CPU SCHEDULING SIMULATOR")
    print("Group: ADET")
    print("Algorithms: FCFS and SRTF")
    print("=" * 65)

    filename = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "input.txt"
    )

    try:
        processes = read_processes(filename)

        print("\nProcesses loaded successfully!")
        print("Number of processes:", len(processes))

        fcfs_results, fcfs_gantt = fcfs(processes)
        srtf_results, srtf_gantt = srtf(processes)

        print_results(
            "FCFS SCHEDULING",
            processes,
            fcfs_results,
            fcfs_gantt
        )

        print_results(
            "SRTF SCHEDULING",
            processes,
            srtf_results,
            srtf_gantt
        )

        compare_algorithms(
            fcfs_results,
            srtf_results,
            processes
        )

        print("\nProgram completed successfully!")

    except FileNotFoundError:
        print("\nERROR: input.txt file not found!")

    except ValueError as error:
        print("\nINPUT ERROR:", error)

    except Exception as error:
        print("\nERROR:", error)

# -----------------------------------------------------
# Start Program
# -----------------------------------------------------

if __name__ == "__main__":
    main()