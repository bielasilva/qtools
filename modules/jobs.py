#!/usr/bin/python3

# Module: modules/jobs.py
# Author: Gabriel Silva
# Description: A better qstat parser that can handle PBS Pro outputs, and provides a more user-friendly interface for monitoring job statuses.

import subprocess, time, pydoc
from datetime import datetime, timedelta
from os import system

import utils

def main(args):
    if args.help:
        from modules import help
        help.HelpMessage.jobs()
    else:
        jobs = utils.parse_qstat(args)

        if args.count:
            count_jobs(jobs)
            exit(0)
        else:
            if args.permanent:
                timer, timer_unit = format_timer(args.timer)
                duration, duration_unit = format_duration(args.duration)
                max_time = datetime.now() + timedelta(**{duration_unit: duration})
                try:
                    while datetime.now() < max_time:
                        system("clear||cls")
                        display_jobs(utils.parse_qstat(args), args.minimal, args.sort, args.parse)
                        print(f"Updating every {args.timer[:-1]} {timer_unit} ... Program will stop at {max_time.strftime('%H:%M %b %d')} or press Ctrl+C.")
                        time.sleep(timer)
                    else:
                        print(f"Reached maximum duration of {args.duration}. Stopping program.")
                except KeyboardInterrupt:
                    print("\nKeyboard interrupt received. Stopping program.")
            else:
                display_jobs(jobs, args.minimal, args.sort, args.parse)


def display_jobs(jobs, minimal=False, sort_field="job_id", parseable=False):
    window_width = int(subprocess.getoutput('tput cols'))
    jobid_width = 6
    queue_width = 10
    time_width = 10
    cpu_width = 5
    mem_width = 6
    state_width = 3
    creation_width = 20 if not minimal else 0
    node_width = 10 if not minimal else 0
    message_width = 10 if not minimal else 0
    max_name_length = max(len(job["name"]) for job in jobs)

    total_fixed_width = jobid_width + queue_width + state_width + creation_width + (time_width * 2) + message_width + cpu_width + mem_width + node_width + 10

    if total_fixed_width + max_name_length > window_width:
        name_width = window_width - total_fixed_width
    else:
        name_width = max_name_length + 2

    try:
        lines_to_print = []

        display_header_top = f"{'Job':<{jobid_width}} {'Job':<{name_width}} {'':<{state_width}} " \
                            f"{'':<{queue_width}} {'Run':<{time_width}} {'Alloc':<{time_width}} " \
                            f"{'Alloc':<{cpu_width}} {'Alloc':<{mem_width}}"
        display_header = f"{'ID':<{jobid_width}} {'Name':<{name_width}} {'St':<{state_width}} " \
                            f"{'Queue':<{queue_width}} {'Time':<{time_width}} {'Time':<{time_width}} " \
                            f"{'CPUs':<{cpu_width}} {'MEM':<{mem_width}}"
        display_separator = f"{'-'* jobid_width} {'-'*name_width} {'-'*state_width} " \
                            f"{'-'* queue_width} {'-'*time_width} {'-'*time_width} " \
                            f"{'-'* cpu_width} {'-'*mem_width}"
        
        if not minimal:
            display_header += f" {'Created':<{creation_width}} {'Message':<{message_width}} {'Node':<{node_width}}"
            display_separator += f" {'-'* creation_width} {'-'*message_width} {'-'*node_width}"
        
        header = display_header_top + "\n" + display_header + "\n" + display_separator + "\n"

        jobs = sorted(jobs, key=lambda x: x[sort_field])

        if parseable:
            for job in jobs:
                display_line = f"{job['job_id']}\t{job['name']}\t{job['status']}\t{job['queue']}\t" \
                    f"{job['walltime']}\t{job['allocated_time']}\t{job['allocated_cpus']}\t" \
                    f"{job['allocated_mem']}\t{job['create_time']}\t{job['message']}\t{job['allocated_node']}"
                lines_to_print.append(display_line)
            print("\n".join(lines_to_print))
        else:
            for job in jobs:
                display_line = f"{job['job_id']:<{jobid_width}} {job['name'][:name_width]:<{name_width}} " \
                               f"{job['status']:<{state_width}} {job['queue']:<{queue_width}} " \
                               f"{job['walltime']:<{time_width}} {job['allocated_time']:<{time_width}} " \
                               f"{job['allocated_cpus']:<{cpu_width}} {job['allocated_mem']:<{mem_width}} "
                if not minimal:
                    display_line += f"{job['create_time']:<{creation_width}} {job['message']:<{message_width}} {job['allocated_node']:<{node_width}}"
                
                lines_to_print.append(display_line)

            if len(lines_to_print) > 50:  # If there are more than 50 lines, use a pager
                pydoc.pager(header + "\n".join(lines_to_print))
            else:
                print(header + "\n".join(lines_to_print))

    except ValueError:
        print("Error: Terminal width is too small to display job information properly.")
        exit(1)


def count_jobs(jobs):
    state_counts = {}

    for job in jobs:
        state = job['status']
        state_counts[state] = state_counts.get(state, 0) + 1

    print("Job State Counts:")
    for state, count in state_counts.items():
        print(f"{state}: {count}")

    print(f"Total Jobs: {len(jobs)}")

def format_timer(timer):
    """
    Converts a timer string with suffixes (e.g., '10s', '5m', '2h') into seconds.
    """
    if timer.endswith('s') or timer[-1].isdigit():
        return int(timer[:-1]), "seconds"
    elif timer.endswith('m'):
        return int(timer[:-1]) * 60, "minutes"
    elif timer.endswith('h'):
        return int(timer[:-1]) * 3600, "hours"
    else:
        raise ValueError("Invalid timer format. Use 's' for seconds, 'm' for minutes, or 'h' for hours (e.g., 10s, 5m, 2h). Note: If no suffix is provided, it will be treated as seconds.")


def format_duration(duration):
    """
    Converts a duration string with suffixes (e.g., '10s', '5m', '2h') into digit and unit.
    """
    if duration.endswith('s') or duration[-1].isdigit():
        return int(duration[:-1]), "seconds"
    elif duration.endswith('m'):
        return int(duration[:-1]), "minutes"
    elif duration.endswith('h'):
        return int(duration[:-1]), "hours"
    else:
        raise ValueError("Invalid duration format. Use 's' for seconds, 'm' for minutes, or 'h' for hours (e.g., 10s, 5m, 2h). Note: If no suffix is provided, it will be treated as seconds.")

def queued_job_message(comment):
    if not comment:
        return "Queued"

    parts = comment.split(":")
    if len(parts) >= 3:
        return f"No {parts[2].strip()}"

    return comment.strip()


