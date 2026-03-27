# better_qstat

`better_qstat` is a small command-line helper for PBS Pro clusters. It wraps `qstat` and related PBS tools, parses their JSON output, and prints a more readable summary for jobs and queues.

The main goal is to make day-to-day queue monitoring easier than scanning raw `qstat` output, especially when you want quick visibility into:

- job state
- queue placement
- runtime vs allocated walltime
- requested CPUs and memory
- why queued jobs are waiting

## What the project currently does

The repository provides a Python entrypoint, [better_qstat.py](/home/aubgxs001/repos/better_qstat/better_qstat.py), with these subcommands:

- `jobs`: implemented and is the main feature
- `queue`: implemented
- `nodes`: present but explicitly marked as under development
- `cancel`: implemented for targeted job cancellation

## Requirements

- Python 3
- A PBS Pro environment with these commands available in `PATH`:
  - `qstat`
  - `qdel`
  - `pbsnodes`
- PBS tools must support JSON output flags such as `qstat -F json`

There are no third-party Python dependencies in this repository.

## Running the tool

From the repository root:

```bash
python3 better_qstat.py --help
```

Show all jobs:

```bash
python3 better_qstat.py jobs
```

Show queue information:

```bash
python3 better_qstat.py queue
```

Try the nodes command:

```bash
python3 better_qstat.py nodes
```

At the moment, `nodes` prints a message saying it is not yet implemented.

## `jobs` command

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
python3 better_qstat.py jobs
```

Show only queued jobs:

```bash
python3 better_qstat.py jobs --status Q
```

The status filter also accepts names like `queued`, `running`, `held`, `waiting`, `exiting`, and `begun`.

Count jobs by state instead of printing the table:

```bash
python3 better_qstat.py jobs --count
```

Search job names case-insensitively:

```bash
python3 better_qstat.py jobs --grep train
```

Show a smaller table:

```bash
python3 better_qstat.py jobs --minimal
```

Produce tab-separated parseable output:

```bash
python3 better_qstat.py jobs --parse
```

Sort by another field:

```bash
python3 better_qstat.py jobs --sort walltime
python3 better_qstat.py jobs --sort job_name
python3 better_qstat.py jobs --sort queue
```

Refresh continuously every 10 seconds:

```bash
python3 better_qstat.py jobs --permanent
```

Refresh every 30 seconds for 4 hours:

```bash
python3 better_qstat.py jobs --permanent --timer 30s --duration 4h
```

### `jobs` options

```text
-c, --count       Count the number of jobs in each status
-s, --status      Filter by status, for example Q or R
-P, --permanent   Refresh repeatedly until the duration expires or Ctrl+C
--timer           Refresh interval, such as 10s, 5m, or 2h
--duration        Maximum runtime for permanent mode
--minimal         Hide creation date, message, and node columns
--grep            Case-insensitive search on job name
--parse           Print machine-friendly tab-separated rows
--sort            Sort by a job field, default is job_id
```

## `queue` command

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
python3 better_qstat.py queue
```

## `nodes` command

The repository contains early code for parsing:

```bash
pbsnodes -a -F json
```

but the command currently exits immediately with an "under development" message. It should be treated as unfinished.

## `cancel` command

The `cancel` subcommand uses the same PBS job parsing as `jobs`, then cancels only the jobs that match your selector.

Supported selectors:

- `--job-id` for one exact PBS job ID
- `--status` for PBS state filters like `Q`, `R`, or `queued`
- `--grep` for a case-insensitive job-name match

For safety, the command refuses to run unless at least one of those selectors is provided.

Examples:

```bash
python3 better_qstat.py cancel --job-id 12345
python3 better_qstat.py cancel --grep train --dry-run
python3 better_qstat.py cancel --status queued
python3 better_qstat.py cancel --status R --grep debug --force
```

Behavior:

- matching jobs are listed before cancellation
- `--dry-run` shows what would be cancelled without calling `qdel`
- without `--force`, each matching job asks for confirmation
- with `--force`, all matching jobs are cancelled without prompting

## Notes and limitations

- This tool is designed around PBS Pro JSON output, not generic schedulers.
- Terminal width affects the formatted table output.
- The code assumes PBS fields such as job comments are present in a format it can parse.
- `jobs` is the most polished command today.
- `nodes` still needs work.

## Project structure

- [better_qstat.py](/home/aubgxs001/repos/better_qstat/better_qstat.py): CLI entrypoint
- [module_jobs.py](/home/aubgxs001/repos/better_qstat/module_jobs.py): job parsing, filtering, display, and refresh loop
- [module_queue.py](/home/aubgxs001/repos/better_qstat/module_queue.py): queue summary
- [module_nodes.py](/home/aubgxs001/repos/better_qstat/module_nodes.py): unfinished node inspection
- [module_cancel.py](/home/aubgxs001/repos/better_qstat/module_cancel.py): targeted job cancellation workflow
