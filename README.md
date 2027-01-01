# Waterfall and Agile Simulation

As part of a master's thesis, we built a discrete-event simulation in Python with SimPy to compare how changing requirements affect project duration and cost under Waterfall and Agile. We modeled the development of a hypothetical mobile app that lets therapists at a rehabilitation clinic view their daily schedules.

## How the simulation works

Both simplified models start with seven requirements. Each new change request adds one work item. The three scenarios differ in the daily probability of a new request (0%, 10% or 30%).

**Waterfall.** The model groups early requests with the seven initial requirements and puts later requests in a second batch. Each batch goes through design, development and testing. All items in a batch finish together when testing ends.

**Agile.** The seven requirements enter the backlog. The model selects items from the front of the backlog at the start of each sprint and marks them as complete at the end. New requests join the backlog without changing the sprint in progress.

## Python implementation

We addressed the following challenges when building the model.

- **Modeling time.** SimPy tracks the timing of development phases, sprints and incoming change requests.
- **Handling concurrent events.** In the Agile model, one SimPy process runs the sprints while another adds incoming requests to the backlog.
- **Comparing the two approaches.** The program generates one random schedule per run so both models receive the same requests on the same days.
- **Reproducing results.** A fixed sequence of random seeds lets requests vary between runs while keeping the entire experiment reproducible.
- **Tracking individual items.** We use lists to group items by ID and dictionaries to record when each item enters the model and how long it takes to finish, including waiting time (*flow time*).
- **Automating experiments.** The program repeats each scenario, calculates summary statistics and compares the results with the no-change scenario for each approach.

## Key results

With the default settings, we ran each scenario 1,000 times per approach, for a total of 6,000 simulations.

With a 30% daily chance of a change request, we measured how much longer each approach took on average compared with its own baseline without changes.

- **Waterfall** — 69.87 additional working days
- **Agile** — 55.80 additional working days

Modeled costs also rose more under Waterfall. Changes added more time under Waterfall than under Agile across all alternative timing settings tested in the thesis.

## Installing SimPy

We used Python 3.13.5 and SimPy 4.1.1 for the thesis simulations.

If SimPy isn't already installed, run this command in your active virtual environment.

```bash
python -m pip install simpy
```

## Running the simulation

With your virtual environment active, run this command from the project directory.

```bash
python simulation.py
```

The program prints summary statistics for the number of change requests, project duration, project cost and average flow time.

[Simulation output with the default settings](docs/simulation-output.txt)

## Adjusting the simulation

The settings at the top of [simulation.py](simulation.py) control the probability of new requests and the duration and capacity of Waterfall phases and Agile sprints.

| Parameter | What it controls |
| --- | --- |
| `NUMBER_OF_SCENARIO_REPETITIONS` | Number of runs per scenario for each approach |
| `PRINT_PROCESS_LOG` | Whether to print a detailed log of simulation events |
| `PRINT_ALL_REPETITION_RESULTS` | Whether to print the results of each individual run |

## Use of AI

We used ChatGPT (OpenAI, GPT-5 and GPT-6 series) to help develop the code and prepare this repository.
