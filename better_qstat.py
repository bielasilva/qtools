#!/usr/bin/python3

# Author: Gabriel Silva
# Description: A better qstat parser that can handle PBS Pro outputs, and provides a more user-friendly interface for monitoring job statuses.

import argparse
import module_jobs, module_queue, module_cancel, module_nodes, module_efficiency

def main():
    
    
    parser = argparse.ArgumentParser(description='A better qstat parser for PBS Pro.')
    subparsers = parser.add_subparsers(dest="cmd", help="Available commands")
    parser_queue = subparsers.add_parser("queue", help="Show queue information")
    parser_queue.set_defaults(func=module_queue.main)
    
    parser_nodes = subparsers.add_parser("nodes", help="Show node information")
    parser_nodes.set_defaults(func=module_nodes.main)
    
    parser_efficiency = subparsers.add_parser("efficiency", help="Show job efficiency information")
    parser_efficiency.add_argument("-n", "--njobs", help="Show the last n jobs", type=int, default=10)
    parser_efficiency.add_argument("-g", "--grep", help="Search for jobs containing a specific string", type=str, default=None)
    parser_efficiency.set_defaults(func=module_efficiency.main)

    parser_jobs = subparsers.add_parser("jobs", help="Show job information")
    parser_jobs.set_defaults(func=module_jobs.main)
    parser_jobs.add_argument("-c", "--count", help="Count the number of jobs in each status", action="store_true", default=False)
    parser_jobs.add_argument("-s", "--status", help="Search for jobs in a specific status (e.g., Q, R)", type=str, default=None)
    parser_jobs.add_argument("-P", "--permanent", help="Keep the script running and update at a specified interval (default: 10s, modify with --timer)", action="store_true", default=False)
    parser_jobs.add_argument("--timer", help="Update interval in seconds, minutes or hours (e.g., 10s, 5m, 2h). No suffix means seconds.", type=str, default="10s")
    parser_jobs.add_argument("--duration", help="Maximum duration to run in hours (e.g., 24h)", type=str, default="2h")
    parser_jobs.add_argument("--minimal", help="Show a minimal output without creation data and node information", action="store_true", default=False)
    parser_jobs.add_argument("--grep", help="Search for jobs containing a specific string. This is case-insensitive.", type=str, default=None)
    parser_jobs.add_argument("--parse", help="Makes output parseable", action="store_true", default=False)
    parser_jobs.add_argument("--sort", help="Sort jobs by a specific field (e.g., job_id, job_name, user, status, queue, create_time, walltime)", type=str, default="job_id")
    
    parser_cancel = subparsers.add_parser("cancel", help="Cancel a job")
    parser_cancel.set_defaults(func=module_cancel.main)
    parser_cancel.add_argument("-i", "--job-id", help="Cancel a specific job by ID", type=str, default=None)
    parser_cancel.add_argument("-g", "--grep", help="Search for jobs containing a specific string", type=str, default=None)
    parser_cancel.add_argument("-s", "--status", help="Search for jobs in a specific status (e.g., Q, R)", type=str, default=None)
    parser_cancel.add_argument("-n", "--dry-run", help="Show what would be cancelled without actually cancelling", action="store_true", default=False)
    parser_cancel.add_argument("-f", "--force", help="Force cancellation without confirmation", action="store_true", default=False)

    args = parser.parse_args()
    
    if hasattr(args, 'func'):
        args.func(args)
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
