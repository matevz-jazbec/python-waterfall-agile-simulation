# I used ChatGPT (OpenAI, GPT-5 and GPT-6 series) to help develop this code.

"""Compare simplified Waterfall and Agile models with and without requirements changes."""

import math
import random
import statistics

import simpy

# Shared parameters.

INITIAL_REQUIREMENT_IDS = [1, 2, 3, 4, 5, 6, 7]

FIRST_CHANGE_REQUEST_ID = max(INITIAL_REQUIREMENT_IDS) + 1

# Key: scenario name.
# Value: probability of a change request (CR) arriving on a given day.
SCENARIOS = {
    "scenario_1_no_CR": 0.00,
    "scenario_2_CR_arrival_rate_low": 0.10,
    "scenario_3_CR_arrival_rate_high": 0.30,
}

# Change requests can arrive from day 1 up to, but excluding, this day.
CHANGE_REQUEST_ARRIVAL_END = 40

# A fixed starting seed makes the simulation reproducible.
RANDOM_SEED = 42

NUMBER_OF_SCENARIO_REPETITIONS = 1000

# Set to True to print a detailed process log.
PRINT_PROCESS_LOG = False

# Set to True to print the results of every run in each scenario.
PRINT_ALL_REPETITION_RESULTS = False

COST_PER_TIME_UNIT = 1000


# Waterfall parameters.

DESIGN_CAPACITY = 1
DEVELOPMENT_CAPACITY = 2
TESTING_CAPACITY = 1

DESIGN_TIME = 2
DEVELOPMENT_TIME = 4
TESTING_TIME = 2

WATERFALL_PHASES = [
    ("Design", DESIGN_CAPACITY, DESIGN_TIME),
    ("Development", DEVELOPMENT_CAPACITY, DEVELOPMENT_TIME),
    ("Testing", TESTING_CAPACITY, TESTING_TIME),
]


# Agile parameters.

SPRINT_LENGTH = 10
SPRINT_WORK_ITEM_CAPACITY = 2


# Shared functions for generating inputs and summarizing results.


def create_change_request_arrival_plan(
    change_request_arrival_rate,
    change_request_id,
    current_repetition_seed,
):
    """Generate change request arrival times and IDs using the daily arrival probability."""

    random_generator = random.Random(current_repetition_seed)
    change_requests = []

    for arrival_time in range(1, CHANGE_REQUEST_ARRIVAL_END):
        if random_generator.random() < change_request_arrival_rate:
            change_requests.append((arrival_time, change_request_id))
            change_request_id += 1

    return change_requests


def create_summary_for_one_repetition(
    scenario_name,
    repetition_number,
    change_requests,
    work_items,
    project_duration,
):
    """Summarize the results of one run of a scenario."""

    change_request_count = len(change_requests)
    project_cost = project_duration * COST_PER_TIME_UNIT

    flow_times = []
    for work_item in work_items.values():
        flow_times.append(work_item["flow_time"])

    average_flow_time = statistics.mean(flow_times)

    return {
        "scenario_name": scenario_name,
        "repetition_number": repetition_number,
        "change_request_count": change_request_count,
        "project_duration": project_duration,
        "project_cost": project_cost,
        "average_flow_time": average_flow_time,
    }


# Waterfall model.


def run_waterfall_simulation(
    scenario_name,
    repetition_number,
    change_requests,
):
    """Create the simulation environment and run the Waterfall model once."""

    print_simulation_start_log(
        "Waterfall",
        scenario_name,
        repetition_number,
        change_requests,
    )

    env = simpy.Environment()

    # Store all Waterfall work items in one dictionary.
    # Each ID maps to an item's type, entry time and flow time.
    waterfall_work_items = {}

    for work_item_id in INITIAL_REQUIREMENT_IDS:
        waterfall_work_items[work_item_id] = {
            "type": "Requirement",
            "entry_time": env.now,
            "flow_time": None,
        }

    # Packages hold only IDs. The details are stored in waterfall_work_items.
    waterfall_packages = {
        "initial": INITIAL_REQUIREMENT_IDS.copy(),
        "late": [],
    }

    planned_design_rounds = math.ceil(len(INITIAL_REQUIREMENT_IDS) / DESIGN_CAPACITY)
    # The design freeze is the last day a change request can join the initial package.
    # Calculate this cutoff from the original requirements only.
    design_freeze_time = planned_design_rounds * DESIGN_TIME

    split_change_requests_by_design_freeze(
        change_requests,
        design_freeze_time,
        waterfall_packages,
        waterfall_work_items,
    )

    # The initial package goes through design, development and testing in sequence.
    run_waterfall_package(
        env,
        waterfall_packages["initial"],
        waterfall_work_items,
    )

    if waterfall_packages["late"]:
        # Wait for the last change request before starting the late package.
        last_arrival_time = max(
            waterfall_work_items[work_item_id]["entry_time"]
            for work_item_id in waterfall_packages["late"]
        )

        if env.now < last_arrival_time:
            env.run(until=last_arrival_time)

        # The late package goes through the same three phases.
        run_waterfall_package(
            env,
            waterfall_packages["late"],
            waterfall_work_items,
        )

    project_duration = env.now

    waterfall_summary = create_summary_for_one_repetition(
        scenario_name,
        repetition_number,
        change_requests,
        waterfall_work_items,
        project_duration,
    )

    return waterfall_summary


def split_change_requests_by_design_freeze(
    change_requests,
    design_freeze_time,
    waterfall_packages,
    waterfall_work_items,
):
    """Record each change request and assign it to the initial or late Waterfall package."""

    print_process_log(f"Design freeze: day {design_freeze_time}")
    print_process_log("")

    for arrival_time, change_request_id in change_requests:
        waterfall_work_items[change_request_id] = {
            "type": "Change Request",
            "entry_time": arrival_time,
            "flow_time": None,
        }

        if arrival_time <= design_freeze_time:
            waterfall_packages["initial"].append(change_request_id)
        else:
            waterfall_packages["late"].append(change_request_id)


def run_waterfall_package(
    env,
    waterfall_package,
    waterfall_work_items,
):
    """Run a Waterfall package through all phases and calculate each item's flow time."""

    # Run design, development and testing in sequence.
    for phase_name, phase_capacity, phase_time in WATERFALL_PHASES:
        run_waterfall_phase(
            env,
            phase_name,
            phase_capacity,
            phase_time,
            waterfall_package,
            waterfall_work_items,
        )

    # All items in a package finish together, but their entry times can differ.
    for work_item_id in waterfall_package:
        entry_time = waterfall_work_items[work_item_id]["entry_time"]
        waterfall_work_items[work_item_id]["flow_time"] = env.now - entry_time


def run_waterfall_phase(
    env,
    phase_name,
    phase_capacity,
    phase_time,
    waterfall_package,
    waterfall_work_items,
):
    """Run one Waterfall phase."""

    # Calculate the phase duration.
    work_item_count_in_package = len(waterfall_package)
    number_of_phase_rounds = math.ceil(work_item_count_in_package / phase_capacity)
    phase_duration = number_of_phase_rounds * phase_time

    # Collect counts for the process log.
    initial_requirement_count_in_package = 0
    change_request_count_in_package = 0

    for work_item_id in waterfall_package:
        work_item_type = waterfall_work_items[work_item_id]["type"]

        if work_item_type == "Requirement":
            initial_requirement_count_in_package += 1
        elif work_item_type == "Change Request":
            change_request_count_in_package += 1

    if env.now > 0:
        print_process_log("")
    print_process_log(f"Day {env.now}: {phase_name} phase started")
    print_process_log(
        f"Initial requirements in this package: {initial_requirement_count_in_package}"
    )
    print_process_log(
        f"Change requests in this package: {change_request_count_in_package}"
    )
    print_process_log(f"Rounds in this phase: {number_of_phase_rounds}")
    print_process_log(f"Phase duration: {phase_duration} days")

    # Advance the simulation clock to the end of this phase before starting the next one.
    phase_end_time = env.now + phase_duration
    env.run(until=phase_end_time)

    print_process_log(f"Day {env.now}: {phase_name} phase completed")


# Agile model.


def run_agile_simulation(
    scenario_name,
    repetition_number,
    change_requests,
):
    """Create the simulation environment and run the Agile model once."""

    print_simulation_start_log(
        "Agile",
        scenario_name,
        repetition_number,
        change_requests,
    )

    env = simpy.Environment()

    # The backlog holds items that have arrived
    # and are waiting to be selected for a sprint.
    backlog = []

    # Track all work items that have entered the Agile process.
    agile_work_items = {}

    # The simulation ends when all initial requirements and change requests are complete.
    total_work_item_count = len(INITIAL_REQUIREMENT_IDS) + len(change_requests)

    # Run the sprint process and the change request arrival process concurrently.
    env.process(
        run_agile_sprints(
            env,
            backlog,
            agile_work_items,
            total_work_item_count,
        )
    )

    # New requests join the backlog without changing the current sprint.
    env.process(
        add_change_requests_to_backlog(
            env,
            backlog,
            change_requests,
            agile_work_items,
        )
    )

    env.run()

    project_duration = env.now

    agile_summary = create_summary_for_one_repetition(
        scenario_name,
        repetition_number,
        change_requests,
        agile_work_items,
        project_duration,
    )

    return agile_summary


def run_agile_sprints(
    env,
    backlog,
    agile_work_items,
    total_work_item_count,
):
    """Add the initial requirements to the backlog and run sprints until all items are complete."""

    for work_item_id in INITIAL_REQUIREMENT_IDS:
        backlog.append(work_item_id)
        agile_work_items[work_item_id] = {
            "type": "Requirement",
            "entry_time": env.now,
            "flow_time": None,
        }

    sprint_number = 1
    finished_work_item_count = 0

    while finished_work_item_count < total_work_item_count:
        # The backlog may be temporarily empty while more requests are due to arrive.
        if not backlog:
            yield env.timeout(1)
        else:
            current_sprint_work_items = backlog[:SPRINT_WORK_ITEM_CAPACITY]
            del backlog[:SPRINT_WORK_ITEM_CAPACITY]

            # Wait for the current sprint to finish
            # before selecting items for the next sprint.
            yield env.process(
                run_sprint(
                    env,
                    sprint_number,
                    current_sprint_work_items,
                    agile_work_items,
                )
            )

            # Count completed items to determine when to stop.
            finished_work_item_count += len(current_sprint_work_items)
            sprint_number += 1


def add_change_requests_to_backlog(
    env,
    backlog,
    change_requests,
    agile_work_items,
):
    """Add each change request to the backlog at its arrival time."""

    for arrival_time, change_request_id in change_requests:
        yield env.timeout(arrival_time - env.now)

        backlog.append(change_request_id)
        agile_work_items[change_request_id] = {
            "type": "Change Request",
            "entry_time": env.now,
            "flow_time": None,
        }

        print_process_log(
            f"Day {env.now}: Change Request {change_request_id} - "
            f"added to the backlog"
        )


def run_sprint(
    env,
    sprint_number,
    current_sprint_work_items,
    agile_work_items,
):
    """Run one sprint and record the flow time of each selected item."""

    # Log the selected items without advancing the simulation clock.
    if sprint_number > 1:
        print_process_log("")
    print_process_log(f"Day {env.now}: Sprint {sprint_number} - started")

    for work_item_id in current_sprint_work_items:
        work_item_type = agile_work_items[work_item_id]["type"]
        print_process_log(
            f"Day {env.now}: {work_item_type} {work_item_id} - selected for sprint "
            f"{sprint_number}"
        )

    # Wait for the full sprint to elapse.
    yield env.timeout(SPRINT_LENGTH)

    for work_item_id in current_sprint_work_items:
        work_item_type = agile_work_items[work_item_id]["type"]
        entry_time = agile_work_items[work_item_id]["entry_time"]
        agile_work_items[work_item_id]["flow_time"] = env.now - entry_time

        print_process_log(
            f"Day {env.now}: {work_item_type} {work_item_id} - "
            f"completed in sprint {sprint_number}"
        )

    print_process_log(f"Day {env.now}: Sprint {sprint_number} - completed")


# Statistical calculations.


def calculate_avg_min_max_std(values):
    """Return the mean, minimum, maximum and sample standard deviation."""

    average_value = statistics.mean(values)
    minimum_value = min(values)
    maximum_value = max(values)

    if len(values) > 1:
        standard_deviation = statistics.stdev(values)
    else:
        standard_deviation = 0

    return average_value, minimum_value, maximum_value, standard_deviation


def calculate_average_values_for_scenario(
    scenario_summaries,
    scenario_name,
):
    """Calculate the mean of each main metric for one scenario."""

    project_durations = []
    project_costs = []
    average_flow_times = []

    for summary in scenario_summaries:
        if summary["scenario_name"] == scenario_name:
            project_durations.append(summary["project_duration"])
            project_costs.append(summary["project_cost"])
            average_flow_times.append(summary["average_flow_time"])

    average_project_duration = statistics.mean(project_durations)
    average_project_cost = statistics.mean(project_costs)
    average_flow_time = statistics.mean(average_flow_times)

    return {
        "project_duration": average_project_duration,
        "project_cost": average_project_cost,
        "average_flow_time": average_flow_time,
    }


# Process logging.


def print_process_log(log_text):
    """Print a process log message if logging is enabled."""

    if PRINT_PROCESS_LOG:
        print(log_text)


def print_simulation_start_log(
    approach_name,
    scenario_name,
    repetition_number,
    change_requests,
):
    """Log the initial conditions for one simulation run."""

    print_process_log("")
    print_process_log("=" * 60)
    print_process_log(f"Approach: {approach_name}")
    print_process_log(f"Scenario: {scenario_name}")
    print_process_log(f"Run: {repetition_number}")
    print_process_log(f"Change requests (day, ID): {change_requests}")
    print_process_log("=" * 60)


# Results reporting.


def print_all_repetition_results(scenario_summaries):
    """Print the results of each run in each scenario."""

    if PRINT_ALL_REPETITION_RESULTS:
        print("=" * 60)
        print("Results by scenario and run")
        print("=" * 60)

        for summary in scenario_summaries:
            print(
                f"{summary['scenario_name']:<32}: "
                f"run {summary['repetition_number']:03}, "
                f"change requests = {summary['change_request_count']:02}, "
                f"duration = {summary['project_duration']}, "
                f"cost = {summary['project_cost']}, "
                f"mean flow time = {summary['average_flow_time']:.2f}"
            )

        print()


def print_scenario_statistics(scenario_summaries):
    """Print summary statistics for each scenario."""

    print("=" * 60)
    print("Summary by scenario")
    print("=" * 60)

    for scenario_name in SCENARIOS:
        change_request_counts = []
        project_durations = []
        project_costs = []
        average_flow_times = []

        for summary in scenario_summaries:
            if summary["scenario_name"] == scenario_name:
                change_request_counts.append(summary["change_request_count"])
                project_durations.append(summary["project_duration"])
                project_costs.append(summary["project_cost"])
                average_flow_times.append(summary["average_flow_time"])

        (
            avg_change_request_count,
            min_change_request_count,
            max_change_request_count,
            std_change_request_count,
        ) = calculate_avg_min_max_std(change_request_counts)

        (
            avg_duration,
            min_duration,
            max_duration,
            std_duration,
        ) = calculate_avg_min_max_std(project_durations)

        (
            avg_cost,
            min_cost,
            max_cost,
            std_cost,
        ) = calculate_avg_min_max_std(project_costs)

        (
            avg_flow,
            min_flow,
            max_flow,
            std_flow,
        ) = calculate_avg_min_max_std(average_flow_times)

        print(scenario_name)
        print(
            f"{'Metric':<28} "
            f"{'mean':>12} "
            f"{'min':>12} "
            f"{'max':>12} "
            f"{'std':>12}"
        )
        print(
            f"{'Change requests':<28} "
            f"{avg_change_request_count:>12.2f} "
            f"{min_change_request_count:>12.0f} "
            f"{max_change_request_count:>12.0f} "
            f"{std_change_request_count:>12.2f}"
        )
        print(
            f"{'Project duration':<28} "
            f"{avg_duration:>12.2f} "
            f"{min_duration:>12.0f} "
            f"{max_duration:>12.0f} "
            f"{std_duration:>12.2f}"
        )
        print(
            f"{'Project cost':<28} "
            f"{avg_cost:>12.2f} "
            f"{min_cost:>12.0f} "
            f"{max_cost:>12.0f} "
            f"{std_cost:>12.2f}"
        )
        print(
            f"{'Flow time':<28} "
            f"{avg_flow:>12.2f} "
            f"{min_flow:>12.2f} "
            f"{max_flow:>12.2f} "
            f"{std_flow:>12.2f}"
        )
        print()


def print_increase_from_baseline(scenario_summaries):
    """Print the absolute increase over the scenario without change requests."""

    short_scenario_names = {
        "scenario_2_CR_arrival_rate_low": "CR_arrival_rate_low",
        "scenario_3_CR_arrival_rate_high": "CR_arrival_rate_high",
    }

    baseline_scenario_name = "scenario_1_no_CR"
    baseline_values = calculate_average_values_for_scenario(
        scenario_summaries,
        baseline_scenario_name,
    )

    increase_rows = [
        ("Project duration", "project_duration"),
        ("Project cost", "project_cost"),
        ("Flow time", "average_flow_time"),
    ]

    print("=" * 60)
    print("Increase over the baseline without change requests")
    print("=" * 60)
    print(
        f"{'Scenario':<24}"
        f"{'Metric':<20}"
        f"{'Increase':>12}"
    )

    for scenario_name in SCENARIOS:
        if scenario_name == baseline_scenario_name:
            continue

        current_values = calculate_average_values_for_scenario(
            scenario_summaries,
            scenario_name,
        )

        short_scenario_name = short_scenario_names.get(
            scenario_name,
            scenario_name,
        )

        for row_text, summary_key in increase_rows:
            current_value = current_values[summary_key]
            baseline_value = baseline_values[summary_key]

            absolute_increase = current_value - baseline_value

            print(
                f"{short_scenario_name:<24}"
                f"{row_text:<20}"
                f"{absolute_increase:>12.2f}"
            )

    print()


def print_model_results(approach_name, scenario_summaries):
    """Print the selected results for one development approach."""

    print()
    print()
    print(approach_name)
    print_all_repetition_results(scenario_summaries)
    print_scenario_statistics(scenario_summaries)
    print_increase_from_baseline(scenario_summaries)


# Run both models.


def main():
    # Collect the results of individual runs for the final statistical summary.
    waterfall_summaries = []
    agile_summaries = []

    # Repeat each scenario the specified number of times.
    # Each repetition uses a different, reproducible seed.
    for scenario_name, change_request_arrival_rate in SCENARIOS.items():
        for repetition_number in range(1, NUMBER_OF_SCENARIO_REPETITIONS + 1):
            current_repetition_seed = RANDOM_SEED + repetition_number - 1

            # Generate the change requests once per repetition.
            # Pass the same list to both models.
            change_requests = create_change_request_arrival_plan(
                change_request_arrival_rate,
                FIRST_CHANGE_REQUEST_ID,
                current_repetition_seed,
            )

            waterfall_summary = run_waterfall_simulation(
                scenario_name,
                repetition_number,
                change_requests,
            )
            waterfall_summaries.append(waterfall_summary)

            agile_summary = run_agile_simulation(
                scenario_name,
                repetition_number,
                change_requests,
            )
            agile_summaries.append(agile_summary)

    # Print the results.
    print_model_results("Waterfall", waterfall_summaries)
    print_model_results("Agile", agile_summaries)

    print("--- end of simulation ---")
    print()


if __name__ == "__main__":
    main()
