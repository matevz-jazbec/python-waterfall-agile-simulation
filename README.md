# Waterfall and Agile Simulation

As part of a master's thesis, we built a discrete-event simulation of the software development process in Python using SimPy. We used it to compare how changes in requirements affect project duration and cost under Waterfall and Agile.

## How the simulation works

Both simplified models start with seven initial requirements. Each new change request adds one work item. The three scenarios differ in the daily probability of a new change request (0%, 10% or 30%).

**Waterfall.** The model groups early change requests with the initial requirements in the first batch and assigns later requests to a second batch. Each batch goes through design, development and testing in sequence. All items in a batch are complete when testing ends.

**Agile.** The initial requirements go into the backlog. At the start of each sprint, the model selects work items from the front of the backlog. New requests join the backlog as they arrive, without changing the scope of the current sprint. The selected items are complete at the end of the sprint.

## Python implementation

We addressed the following challenges when building the model.

- **Modeling time.** We used SimPy to schedule development phases, sprints and the arrival of change requests.
- **Running concurrent processes.** In the Agile model, one SimPy process runs the sprints while another adds change requests to the backlog at their scheduled arrival times.
- **Ensuring a fair comparison.** For each pair of runs, the program generates a single random schedule of change requests. Both models receive the same requests on the same days.
- **Reproducing results.** A fixed sequence of random seeds allows requests to vary between runs while keeping the experiment reproducible.
- **Tracking individual work items.** We used lists and dictionaries to track each item and calculate its *flow time*, the time from arrival to completion, including time spent waiting.
- **Automating experiments and analysis.** With the default settings, the program runs 6,000 simulations, calculates summary statistics and compares each approach's results with its own baseline without changes.

## Simulation results

In both models, changes in requirements increased project duration and cost. The average increases were greater under Waterfall than under Agile. The gap widened as change requests became more frequent. Across all alternative timing settings tested in the thesis, change requests consistently added more time under Waterfall than under Agile. The [terminal output](docs/simulation-output.txt) summarizes the number of change requests, project duration, project cost and average flow time.

The chart below compares the average project duration for Waterfall and Agile across all three scenarios.

<img src="docs/project-duration-by-scenario.png" alt="Average project duration in days for Waterfall and Agile at daily change request probabilities of 0%, 10% and 30%" width="720">

## Running the simulation

We used Python 3.13.5 and SimPy 4.1.1 for the thesis simulations.

If SimPy isn't already installed, run this command in your active virtual environment.
```bash
python -m pip install simpy
```
From the project directory, run the simulation with the same virtual environment active.
```bash
python simulation.py
```

## Adjusting the simulation

At the top of [simulation.py](https://github.com/matevz-jazbec/python-waterfall-agile-simulation/blob/main/simulation.py), you can adjust the number of repetitions per scenario, the daily probability of a new change request, and the duration and capacity of Waterfall phases and Agile sprints. In addition to the default summary, two optional outputs are available. Both are disabled by default.
- Set `PRINT_PROCESS_LOG` to `True` to display a detailed log of simulation events, including the start and end of Waterfall phases and Agile sprints.
- Set `PRINT_ALL_REPETITION_RESULTS` to `True` to display the results of each individual run.

## Note

AI (ChatGPT, OpenAI) was used to assist with coding and the preparation of this repository.
