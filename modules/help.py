#!/usr/bin/python3

# Module: modules/help.py
# Author: Gabriel Silva
# Description: An help module that provides detailed usage information for each command in the qtools utility.

class HelpMessage():

    def general():
        print("Utility  for PBS Pro")
        print("Usage: qtools <command> [options]")
        print("Available commands:")
        print("  queues     (q, queue)  Show queue information")
        print("  nodes      (n, node)   Show node information")
        print("  jobs       (j, job)    Show job information")
        print("  cancel     (c)         Cancel a job")
        print("  efficiency (eff, e)    Show job efficiency information")
        print("\nUse 'qtools <command> -h' for more information on a specific command.")

    def queues():
        print("Usage: qtools queues [options]")
        print("Options: ")
        print("  -h, --help             Show this help message and exit")

    def nodes():
        print("Usage: qtools nodes [options]")
        print("Options:")
        print("  -h, --help             Show this help message and exit")

    def jobs():
        print("Usage: qtools jobs [options]")
        print("Options:")
        print("  -c, --count            Count the number of jobs in each status")
        print("  -s, --status           Search for jobs in a specific status (e.g., Q, R)")
        print("  -P, --permanent        Keep the script running and update at a specified interval (default: 10s, modify with --timer)")
        print("      --timer            Update interval in seconds, minutes or hours (e.g., 10s, 5m, 2h). No suffix means seconds. Default is 10s.")
        print("      --duration         Maximum duration to run in hours (e.g., 24h). Default is 2h.")
        print("      --minimal          Show a minimal output without creation data and node information")
        print("      --grep             Search for jobs containing a specific string. This is case-insensitive.")
        print("      --parse            Makes output parseable")
        print("      --sort             Sort jobs by a specific field (e.g., job_id, job_name, user, status, queue, create_time, walltime). Default is job_id.")
        print("  -h, --help             Show this help message and exit")

    def cancel():
        print("Usage: qtools cancel [options]")
        print("Options:")
        print("  -i, --job-id           Cancel a specific job by ID")
        print("  -g, --grep             Search for jobs containing a specific string")
        print("  -s, --status           Search for jobs in a specific status (e.g., Q, R)")
        print("  -n, --dry-run          Show what would be cancelled without actually cancelling")
        print("  -f, --force            Force cancellation without confirmation")
        print("  -h, --help             Show this help message and exit")

    def efficiency():
        print("Usage: qtools efficiency [options]")
        print("Options:")
        print("  -n, --njobs            Show the last n jobs (default: 10)")
        print("  -g, --grep             Search for jobs containing a specific string (default: None)")
        print("  -h, --help             Show this help message and exit")
