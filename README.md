# Waterfall and Agile Simulation

A discrete-event simulation in Python comparing how changes in software requirements affect project duration, cost and the time it takes to complete individual tasks under Waterfall and Agile.

For my master's thesis, I built a simulation in Python with SimPy to compare how Waterfall and Agile handle the same changes to project requirements. A hypothetical scheduling app for therapists at a rehabilitation clinic provided the setting for the study.

## How the simulation works

Both approaches start with seven initial requirements. As the project progresses, more change requests can arrive. Each adds one work item. The two approaches differ in when they take on that extra work and when they count it as finished.

### Waterfall

The team works on a batch of requirements at a time. The whole batch goes through design, then development, then testing. All items in the batch count as complete when testing finishes.

The first batch contains the seven initial requirements and any change requests that arrive by the end of day 14. This cutoff is the time originally set aside to design the seven initial requirements. Requests that arrive later are collected into a second batch. Once the first batch is complete, the second goes through the same three phases.

### Agile

The team keeps the seven initial requirements in a waiting list called the backlog. At the start of each 10-day sprint, it takes up to two items from the front of the list. Those items count as complete at the end of the sprint. Any new request joins the back of the list and waits its turn. The work already selected for the current sprint continues as planned.

## Simulation scenarios

The percentages in the charts show the daily chance of a new change request. On each working day from day 1 through day 39, that chance is 0% in the baseline scenario, 10% in the second and 30% in the third. At most one request can arrive per day. Both approaches use the same arrival window, which ends just before the shorter baseline project finishes on day 40.

When you run the script once, it automatically simulates each scenario 1,000 times per approach. In every pair of runs, Waterfall and Agile receive the same requests on the same days.

## Key results

With the default settings, projects took longer on average as change requests became more frequent. Agile finished sooner than Waterfall in all three scenarios.

![Mean project duration at 0%, 10% and 30% daily probability of a change request. Waterfall took 44, 67.54 and 113.87 days. Agile took 40, 57.37 and 95.80 days.](docs/project-duration.png)

How much extra time did the changes add? The second chart compares each approach with its own duration without changes. In both scenarios with change requests, the extra work extended Waterfall projects more than Agile projects on average. The gap was larger when changes were more frequent.

![Extra working days compared with each approach's baseline. At 10%, Waterfall added 23.54 days and Agile added 17.37. At 30%, the increases were 69.87 and 55.80 days.](docs/duration-increase.png)

## Model limitations

The model treats all work items as equal in size and uses a fixed cost of 1,000 units per working day. Under that pricing rule, a longer project always costs proportionally more. The figures describe the simulated projects.

## Prerequisites

Python 3.8 or later for SimPy.

## Installation and setup

### 1. Download the project

On GitHub, click Code → Download ZIP and extract the ZIP file.

### 2. Install SimPy

Open a terminal in the extracted project folder. Use `python3` on macOS and Linux. On Windows, use `python` instead.

SimPy is the Python library that keeps track of simulated time. The model uses it to schedule events such as the arrival of a change request or the end of a sprint.

If SimPy is already installed in your Python environment, continue to step 3. Otherwise, install it with the following command.

```
python3 -m pip install simpy
```

### 3. Run the simulation

From the extracted project folder, run the following command.

```
python3 simulation.py
```

The terminal shows the number of change requests, project duration, project cost and average flow time for each scenario. Flow time measures how long an item takes from arrival to completion, including time spent waiting.

## Explore the simulation

In `simulation.py`, the settings are at the top. The Waterfall and Agile functions follow, and `main()` at the end runs both models and prints the results. To try a different setup, change the daily probabilities in `SCENARIOS`, the sprint length in `SPRINT_LENGTH` or the time allowed for a Waterfall development round in `DEVELOPMENT_TIME`. Save the file and run the same command again.

The default output summarizes all runs. To follow the events in a single run of each scenario, edit these two existing settings near the top of the file as shown below.

```
NUMBER_OF_SCENARIO_REPETITIONS = 1
PRINT_PROCESS_LOG = True
```

The log shows when Waterfall phases start and finish, when requests enter the Agile backlog and which items each sprint completes. For a separate line of results per run, set `PRINT_ALL_REPETITION_RESULTS = True`. To reproduce the charts, use the original model settings, 1,000 repetitions and both output flags set to `False`.

## Note

I used AI tools to help revise the code and documentation for this project.
