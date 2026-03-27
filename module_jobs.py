#!/usr/bin/python3

# Module: module_jobs.py
# Author: Gabriel Silva
# Description: A better qstat parser that can handle PBS Pro outputs, and provides a more user-friendly interface for monitoring job statuses.

import json
import subprocess
from datetime import datetime, timedelta
import time
from os import system

def main(args):
    
    jobs = parse_qstat(args)

    if args.count:
        count_jobs(jobs)
    else:
        if args.permanent:
            timer,timer_unit = format_timer(args.timer)
            duration,duration_unit = format_duration(args.duration)
            max_time = datetime.now() + timedelta(**{duration_unit: duration})
            try:
                while datetime.now() < max_time:  # Run for a maximum of 24 hours
                    system("clear||cls")
                    display_jobs(parse_qstat(args), args.minimal, args.sort, args.parse)
                    print(f"Updating every {args.timer[:-1]} {timer_unit} ... Program will stop at {max_time.strftime('%H:%M %b %d')} or press Ctrl+C.")
                    time.sleep(timer)
                else:
                    print(f"Reached maximum duration of {args.duration}. Stopping program.")
            except KeyboardInterrupt:
                print("\nKeyboard interrupt received. Stopping program.")
        else:
            display_jobs(jobs, args.minimal, args.sort, args.parse)

def parse_qstat(args):
    try:
        # Run the qstat command and capture the output
        result= subprocess.run(['qstat', '-f', '-F', 'json'], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        
        if result.returncode != 0:
            print("Error running qstat:", result.stderr)
            exit(1)
        
        # Parse the JSON output from qstat
        result_json = json.loads(result.stdout)

        jobs = []
        
        # for key, value in result_json['Jobs']["32575.asax-pbs1"].items():
        #     print(f"{key}: {value}")
        
        # exit(0)

        for jobId, jobInfo in result_json['Jobs'].items():
            job_id         = jobId.split('.')[0]  # Extract the numeric part of the job ID
            job_name       = jobInfo['Job_Name']
            user           = jobInfo['Job_Owner']
            status         = jobInfo['job_state']
            queue          = jobInfo['queue']
            comment        = jobInfo['comment']
            create_time    = datetime.strptime(jobInfo['ctime'], '%a %b %d %H:%M:%S %Y').strftime('%Y-%m-%d %H:%M:%S')
            walltime       = jobInfo.get('resources_used', {}).get('walltime', 'N/A')
            allocated_time = jobInfo.get('Resource_List', {}).get('walltime', 'N/A')
            allocated_cpus = jobInfo.get('Resource_List', {}).get('ncpus', 'N/A')
            allocated_ram  = kb_to_gb(jobInfo.get('Resource_List', {}).get('mem', 'N/A'))
            allocated_node = jobInfo.get('exec_vnode', {}).split(':')[0][1:] if 'exec_vnode' in jobInfo else 'N/A'
            # allocated_cpus = jobInfo.get('exec_vnode', {}).split(':')[1][6:] if 'exec_vnode' in jobInfo else 'N/A'
            # allocated_ram  = jobInfo.get('exec_vnode', {}).split(':')[2][4:-1] if 'exec_vnode' in jobInfo else 'N/A'
            
            if status == "Q":
                _, reason, reason_object = comment.split(":")
                message = f"No {reason_object.strip()}"
            elif status == "R":
                message = "Running"
            else:
                message = "N/A"

            jobs.append({"job_id": job_id, "job_name": job_name, "user": user,
                        "status": status, "queue": queue, "message": message, "create_time": create_time,
                        "walltime": walltime, "allocated_time": allocated_time, "allocated_cpus": allocated_cpus,
                        "allocated_ram": allocated_ram, "allocated_node": allocated_node})

        jobs = filter_jobs(jobs, status=args.status, grep=args.grep)
        return jobs
    
    except Exception as e:
        print("An error occurred while parsing qstat:", str(e))

def display_jobs(jobs, minimal=False, sort_field="job_id", parseable=False):
    window_width    = int(subprocess.getoutput('tput cols'))
    jobid_width     = 6
    queue_width     = 10
    run_time_width  = 10
    alloctime_width = 12
    cpu_width       = 5
    ram_width       = 6
    state_width     = 3
    creation_width  = 20 if not minimal else 0
    node_width      = 10 if not minimal else 0
    message_width   = 10 if not minimal else 0
    max_name_length = max(len(job["job_name"]) for job in jobs)
    
    total_fixed_width = jobid_width + queue_width + state_width + creation_width + run_time_width + message_width + alloctime_width + cpu_width + ram_width + node_width + 10 # 10 is for spacing and padding

    if total_fixed_width + max_name_length > window_width:
        name_width = window_width - total_fixed_width
    else:
        name_width = max_name_length + 2 # Add some padding to the job name width

    divider_width = total_fixed_width + name_width
    
    # Print the parsed job information in a tabular format
    try:
        # print(f"Checked at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        lines_to_print = []
        
        display_header = f"{'ID':<{jobid_width}} {'Job Name':<{name_width}} {'St':^{state_width}} " \
            f"{'Queue':^{queue_width}} {'Run Time':>{run_time_width}} {'Allocated':>{alloctime_width}} " \
            f"{'CPUs':^{cpu_width}} {'RAM':^{ram_width}} "
        
        if not minimal:
            display_header += f"{'Created':<{creation_width}} {'Message':<{message_width}} {'Node':<{node_width}}"
            divider_width + 2
        
        header = display_header + "\n" + ("-" * divider_width) + "\n"
        
        jobs = sorted(jobs, key=lambda x: x[sort_field])  # Sort jobs based on the specified field

        if parseable:
            for job in jobs:
                display_line = f"{job['job_id']}\t{job['job_name']}\t{job['status']}\t{job['queue']}\t"\
                    f"{job['walltime']}\t{job['allocated_time']}\t{job['allocated_cpus']}\t"\
                    f"{job['allocated_ram']}\t{job['create_time']}\t{job['message']}\t{job['allocated_node']}"
                lines_to_print.append(display_line)
            print("\n".join(lines_to_print))
        else:
            for job in jobs:
                display_line = f"{job['job_id']:<{jobid_width}} {job['job_name'][:name_width]:<{name_width}} "\
                                f"{job['status']:^{state_width}} {job['queue']:^{queue_width}} " \
                                f"{job['walltime']:>{run_time_width}} {job['allocated_time']:>{alloctime_width}} " \
                                f"{job['allocated_cpus']:^{cpu_width}} {job['allocated_ram']:^{ram_width}} "
                if not minimal:
                    display_line += f"{job['create_time']:<{creation_width}} {job['message']:<{message_width}} {job['allocated_node']:<{node_width}}"
                lines_to_print.append(display_line)
                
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

def kb_to_gb(kilobytes):
    """
    Converts a size from kilobytes (KB) to gigabytes (GB).
    Uses the binary convention where 1 GB = 1024 MB and 1 MB = 1024 KB.
    """
    kilobytes = float(kilobytes.rstrip('kb'))
    gigabytes = kilobytes / (1024 * 1024)
    
    return f"{gigabytes:.0f}gb"

def format_timer(timer):
    """
    Converts a timer string with suffixes (e.g., '10s', '5m', '2h') into seconds.
    """
    if timer.endswith('s') or timer[-1].isdigit(): # Consider various suffixes for seconds ('s', 'sec', 'secs', 'second', 'seconds')
        return int(timer[:-1]),"seconds"
    elif timer.endswith('m'): # Consider various suffixes for minutes ('m', 'min', 'mins', 'minute', 'minutes')
        return int(timer[:-1]) * 60,"minutes"
    elif timer.endswith('h'): # Consider various suffixes for hours ('h', 'hr', 'hrs', 'hour', 'hours')
        return int(timer[:-1]) * 3600,"hours"
    else:
        raise ValueError("Invalid timer format. Use 's' for seconds, 'm' for minutes, or 'h' for hours (e.g., 10s, 5m, 2h). Note: If no suffix is provided, it will be treated as seconds.")
    
def format_duration(duration):
    """
    Converts a duration string with suffixes (e.g., '10s', '5m', '2h') into digit and unit.
    """
    if duration.endswith('s') or duration[-1].isdigit(): # Consider various suffixes for seconds ('s', 'sec', 'secs', 'second', 'seconds')
        return int(duration[:-1]),"seconds"
    elif duration.endswith('m'): # Consider various suffixes for minutes ('m', 'min', 'mins', 'minute', 'minutes')
        return int(duration[:-1]),"minutes"
    elif duration.endswith('h'): # Consider various suffixes for hours ('h', 'hr', 'hrs', 'hour', 'hours')
        return int(duration[:-1]),"hours"
    else:
        raise ValueError("Invalid duration format. Use 's' for seconds, 'm' for minutes, or 'h' for hours (e.g., 10s, 5m, 2h). Note: If no suffix is provided, it will be treated as seconds.")
    
def status_decoder(status_code):
    if status_code in ("Q", "q", "queued", "Queued", "QUEUED"):
        return "Q", "Queued"
    elif status_code in ("R", "r", "running", "Running", "RUNNING"):
        return "R", "Running"
    elif status_code in ("H", "h", "held", "Held", "HELD"):
        return "H", "Held"
    elif status_code in ("W", "w", "waiting", "Waiting", "WAITING"):
        return "W", "Waiting"
    elif status_code in ("E", "e", "exiting", "Exiting", "EXITING"):
        return "E", "Exiting"
    elif status_code in ("B", "b", "begun", "Begun", "BEGUN"):
        return "B", "Begun"
    else:
        raise ValueError("An error occurred: invalid value provided.")

# Filter jobs based on status and grep string if provided
def filter_jobs(jobs, status=None, grep=None):
    status_code, status_name = status_decoder(status) if status else (None, None)
    jobs = [job for job in jobs if job["status"] == status_code] if status_code else jobs

    search_string = grep.lower() if grep else None
    jobs = [job for job in jobs if search_string in job["job_name"].lower()] if search_string else jobs

    return jobs