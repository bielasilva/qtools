# qtools

`qtools` is a small command-line helper for PBS Pro clusters. It wraps `qstat` and related PBS tools, parses their JSON output, and prints a more readable summary for jobs and queues. It also provides a convenient interface for targeted job cancellation and has plans for node inspection and job efficiency analysis.

The main goal is to make day-to-day queue monitoring easier than scanning raw `qstat` output, especially when you want quick visibility into:

- job state
- queue placement
- runtime vs allocated walltime
- requested CPUs and memory
- why queued jobs are waiting
- which node a job is running on
- and more

## What the project currently does

The repository provides a Python entrypoint, [qtools.py](/home/aubgxs001/repos/qtools/qtools.py), with these subcommands:

- `jobs`: implemented and is the main feature
- `queue`: implemented
- `nodes`: present but explicitly marked as under development
- `cancel`: implemented for targeted job cancellation
- `efficiency`: implemented for job efficiency analysis
- `help`: shows usage information

## Requirements

- Python 3
- A PBS Pro environment with these commands available in `PATH`:
    - `qstat`
    - `qdel`
    - `qselect`
    - `pbsnodes`
- PBS tools must support JSON output flags such as `qstat -F json`

There are no third-party Python dependencies in this repository.

## Running the tool

From the repository root:

```bash
qtools --help
```

Show all active jobs (Running, Queued or Held):

```bash
qtools jobs
```

Show queue information:

```bash
qtools queue
```

Show node information (currently not implemented):

```bash
qtools nodes
```

At the moment, `nodes` prints a message saying it is not yet implemented.

All the modules also have one or more aliases, so you can also run:

```bash
qtools j
```

## `jobs` command

Aliases: `j`, `job`

This is the most complete part of the project. It runs:

```bash
qstat -f -F json
```

and formats the returned job data into a table.

### Default columns

The full job view includes:

- job ID
- job name
- state
- queue
- run time
- allocated walltime
- allocated CPUs
- allocated RAM
- creation time
- status message
- allocated node

Queued jobs attempt to show a short message derived from the PBS job comment, such as why the job is waiting.

### Useful examples

Show all jobs:

```bash
qtools jobs
```

Show only queued jobs:

```bash
qtools jobs --status Q
```

The status filter also accepts names like `queued`, `running`, `held`, `waiting`, `exiting`, and `begun`.

Count jobs by state instead of printing the table:

```bash
qtools jobs --count
```

Search job names case-insensitively:

```bash
qtools jobs --grep train
```

Show a smaller table:

```bash
qtools jobs --minimal
```

Produce tab-separated parseable output:

```bash
qtools jobs --parse
```

Sort by another field:

```bash
qtools jobs --sort walltime
qtools jobs --sort job_name
qtools jobs --sort queue
```

Refresh continuously every 10 seconds:

```bash
qtools jobs --permanent
```

Refresh every 30 seconds for 4 hours:

```bash
qtools jobs --permanent --timer 30s --duration 4h
```

### `jobs` options

```text
-c, --count       Count the number of jobs in each status
-s, --status      Filter by status, for example Q or R. Also accepts queued, running, held, waiting, exiting, and begun
-P, --permanent   Refresh repeatedly until the duration expires or Ctrl+C
--timer           Refresh interval, such as 10s, 5m, or 2h
--duration        Maximum runtime for permanent mode
--minimal         Hide creation date, message, and node columns
--grep            Case-insensitive search on job name
--parse           Print machine-friendly tab-separated rows
--sort            Sort by a job field, default is job_id
```

## `queue` command

Aliases: `q`, `queues`

The `queue` subcommand runs:

```bash
qstat -Q -f -F json
```

and prints a queue summary including:

- queue name
- CPU limit
- memory limit
- walltime limit
- counts of jobs in transit, queued, held, waiting, running, exiting, and begun states

Example:

```bash
qtools queue
```

## `nodes` command

Aliases: `n`, `node`

The repository contains early code for parsing:

```bash
pbsnodes -a -F json
```

but the command currently exits immediately with an "under development" message. It should be treated as unfinished.

## `cancel` command

Aliases: `c`

The `cancel` subcommand uses the same PBS job parsing as `jobs`, then cancels only the jobs that match your selector.

Supported selectors:

- `-j | --job-id` for one exact PBS job ID
- `-s | --status` for PBS state filters like `Q`, `R`, or `queued`
- `-g | --grep` for a case-insensitive job-name match

For safety, the command refuses to run unless at least one of those selectors is provided.
Additionally, unless you use `--force`, the command asks for confirmation before cancellation of each matching job.

Examples:

```bash
qtools cancel --job-id 12345
qtools cancel --grep train --dry-run
qtools cancel --status queued
qtools cancel --status R --grep debug --force
```

Behavior:

- matching jobs are listed before cancellation
- `--dry-run` shows what would be cancelled without calling `qdel`
- without `--force`, each matching job asks for confirmation
- with `--force`, all matching jobs are cancelled without prompting

### `cancel` options

```text
-j, --job-id     Cancel a specific job by its PBS job ID
-s, --status     Cancel jobs by status, for example Q or R. Also accepts queued, running, held, waiting, exiting, and begun
-g, --grep       Cancel jobs with a case-insensitive name match
-n, --dry-run    Show which jobs would be cancelled without actually cancelling
-f, --force      Skip confirmation prompts and cancel all matches immediately
```

## `efficiency` command

Aliases: `eff`, `e`

The `efficiency` subcommand calculates and displays the resource utilization efficiency of jobs.

This command parses job data to compute efficiency metrics such as:

- CPU efficiency:
    $$\text{CPU efficiency} = \frac{\text{CPUs}\times\text{Runtime}}{\text{Actual CPU Time}}$$
    The CPU efficiency is a metric on the parallel efficiency of the job.
- Memory efficiency:
    $$\text{RAM efficiency} = \frac{\text{Used Memory}}{\text{Requested Memory}}$$
    The RAM efficiency is a metric on how well the job's memory request matches its actual usage.
- Time efficiency:
    $$\text{Time efficiency} = \frac{\text{Actual Runtime}}{\text{Requested Walltime}}$$
    The time efficiency is a metric on how well the job's walltime request matches its actual runtime.

The command prints a table of jobs with their efficiency metrics, sorted by time since finished, with the most recent jobs listed last.
It also color-codes the efficiency values to highlight jobs with poor efficiency.

Example:

```bash
qtools efficiency
```

Supported options:

- `-n | --njobs` for showing only the most recent N finished jobs. Default is 10.
- `-g | --grep` for a case-insensitive job-name match

Example with selectors:

```bash
qtools efficiency --njobs 20 --grep train
```

### `efficiency` options

```text
-n, --njobs      Show only the most recent N finished jobs (default: 10)
-g, --grep       Show jobs with a case-insensitive name match
```

## Filtering and sorting

The `jobs`, `efficiency` and `cancel` commands support filtering by job status and name, as well as sorting for the first two.

Filtering by status accepts both single-letter PBS codes (Q, R, H, W, E, B) and their full names (queued, running, held, waiting, exiting, begun).

It also accepts multiple statuses separated by commas, for example `--status Q,R` to show both queued and running jobs. In this case, they must be separated by commas. If quoted, you can also include spaces after the commas, for example `--status "Q, R"`.

For now, `--grep` is a simple case-insensitive substring match anywhere in the job name. It does not support regular expressions or other advanced patterns.

Sorting is supported for the `jobs` and `efficiency` in different fields according to the command.

|             | job_id | name | user | status | queue | create_time | walltime | mem_efficiency | time_efficiency | cpu_efficiency |
|:-----------:|:------:|:----:|:----:|:------:|:-----:|:-----------:|:--------:|:--------------:|:---------------:|:--------------:|
| `jobs`      | ✓      | ✓    | ✓    | ✓      | ✓     | ✓           | ✓        |                |                 |                |
| `efficiency`| ✓      | ✓    | ✓    |        |       |             |          | ✓              | ✓               | ✓              |

## Notes and limitations

- This tool is designed around PBS Pro JSON output, not generic schedulers.
- Terminal width affects the formatted table output.
- The code assumes PBS fields such as job comments are present in a format it can parse.
- `jobs` is the most polished command today.
- `nodes` still needs work.

## Project structure

- [qtools.py](/home/aubgxs001/repos/qtools/qtools.py): CLI entrypoint
- [module/jobs.py](/home/aubgxs001/repos/qtools/module_jobs.py): job parsing, filtering, display, and refresh loop
- [module/queue.py](/home/aubgxs001/repos/qtools/module_queue.py): queue summary
- [module/nodes.py](/home/aubgxs001/repos/qtools/module_nodes.py): unfinished node inspection
- [module/cancel.py](/home/aubgxs001/repos/qtools/module_cancel.py): targeted job cancellation workflow
- [module/efficiency.py](/home/aubgxs001/repos/qtools/module_efficiency.py): job efficiency analysis and display
- [utils.py](/home/aubgxs001/repos/qtools/utils.py): shared utilities for parsing, formatting, and terminal output
