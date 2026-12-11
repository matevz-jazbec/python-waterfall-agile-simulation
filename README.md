# Waterfall and Agile Simulation

A Python simulation of how changes in software requirements affect project duration, cost and the time it takes to complete individual tasks.

For my master's thesis, I built a simulation in Python with SimPy to compare how Waterfall and Agile handle the same changes to project requirements. A hypothetical scheduling app for therapists at a rehabilitation clinic provided the setting for the study.

## How the simulation works

Both approaches start with seven initial requirements. During the project, a change request can add one more item to the team's workload. The two approaches differ in when they take on that extra work and when they count it as finished.

### Waterfall

The team works on a batch of requirements at a time. The whole batch goes through design, then development, then testing. All items in the batch count as complete when testing finishes.

The first batch contains the seven initial requirements and any change requests that arrive by the end of day 14. This cutoff is the time originally set aside to design the seven initial requirements. Requests that arrive later are collected into a second batch. Once the first batch is complete, the second goes through the same three phases.

### Agile

The team keeps the seven initial requirements in a waiting list called the backlog. At the start of each 10-day sprint, it takes up to two items from the front of the list. Those items count as complete at the end of the sprint. Any new request joins the back of the list and waits its turn. The work already selected for the current sprint continues as planned.

## Simulation scenarios

The three scenarios cover projects with no change requests, occasional change requests and more frequent change requests. I ran each case 1,000 times per approach. In each pair of runs, both approaches received the same requests on the same days.

## Key results

With no changes, the project took 44 working days under Waterfall and 40 under Agile.

![Mean project duration at 0%, 10% and 30% daily probability of a change request. Waterfall took 44, 67.54 and 113.87 days. Agile took 40, 57.37 and 95.80 days.](docs/project-duration.png)

Because the starting durations differ, I compared each approach with its own result without changes. In the scenario with the most frequent changes, requests added an average of 69.87 working days under Waterfall and 55.80 under Agile.

![Extra working days compared with each approach's baseline. At 10%, Waterfall added 23.54 days and Agile added 17.37. At 30%, the increases were 69.87 and 55.80 days.](docs/duration-increase.png)

## Model limitations

The model treats all work items as equal in size and uses a fixed cost of 1,000 units per working day. The results depend on these assumptions and the timing of each phase or sprint.

## Prerequisites

Python 3.8 or later.

## Installation and setup

### 1. Download the project

On GitHub, click Code → Download ZIP and extract the ZIP file.

### 2. Install SimPy

Open a terminal in the extracted project folder. Use `python3` on macOS and Linux. On Windows, use `python` instead.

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

## Note

I used AI tools to help revise the code and documentation for this project.
