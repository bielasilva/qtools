#!/usr/bin/python3

# Module: utils.py
# Author: Gabriel Silva
# Description: Common utility functions for better_qstat.

import json
import subprocess
from datetime import datetime

from modules.jobs import queued_job_message

# Filter jobs based on status and grep string if provided
def filter_jobs(jobs, status=None, grep=None, job_id=None, njobs=None):
    status_codes = status_decoder(status) if status else None
    jobs = [job for job in jobs if job["status"] in status_codes] if status_codes else jobs

    search_string = grep.lower() if grep else None
    jobs = [job for job in jobs if search_string in job["name"].lower()] if search_string else jobs

    normalized_job_id = job_id.split('.')[0] if job_id else None
    jobs = [job for job in jobs if job["job_id"] == normalized_job_id] if normalized_job_id else jobs
    
    jobs = jobs[-njobs:] if njobs else jobs
    
    if not jobs:
            print("No jobs found matching the specified criteria.")
            exit(1)
    else:
        return jobs

def kb_to_gb(kilobytes):
    """
    Converts a size from kilobytes (KB) to gigabytes (GB).
    Uses the binary convention where 1 GB = 1024 MB and 1 MB = 1024 KB.
    """
    if kilobytes == 'N/A':
        return 'N/A'

    kilobytes = float(kilobytes.rstrip('kb'))
    gigabytes = kilobytes / (1024 * 1024)

    return f"{gigabytes:.0f}gb"

def time_to_seconds(time_str):
    """
    Converts a time string in the format HH:MM:SS to total seconds.
    """
    if time_str == 'N/A':
        return 'N/A'

    parts = time_str.split(':')
    if len(parts) != 3:
        raise ValueError(f"Invalid time format: {time_str}. Expected HH:MM:SS.")

    hours, minutes, seconds = map(int, parts)
    total_seconds = (hours * 3600) + (minutes * 60) + seconds
    return total_seconds

class Colors():
    
    def RED(text):
        return f"\033[0;31m{text}\033[0m"
    def GREEN(text):
        return f"\033[0;32m{text}\033[0m"
    def YELLOW(text):
        return f"\033[0;33m{text}\033[0m"
    def BLUE(text):
        return f"\033[0;34m{text}\033[0m"
    def PURPLE(text):
        return f"\033[0;35m{text}\033[0m"
    def CYAN(text):
        return f"\033[0;36m{text}\033[0m"
    def WHITE(text):
        return f"\033[0;37m{text}\033[0m"

def eff_color(efficiency):
    """
    Returns a color based on efficiency percentage.
    Green for >= 80%, Yellow for 50-79%, Red for < 50%, and Cyan for N/A.
    """
    if efficiency == 'N/A':
        return f"{Colors.CYAN(efficiency)}"
    try:
        eff_value = float(efficiency.strip('%'))
        if eff_value >= 80:
            return f"{Colors.GREEN(efficiency)}"
        elif eff_value >= 50:
            return f"{Colors.YELLOW(efficiency)}"
        else:
            return f"{Colors.RED(efficiency)}"
    except ValueError:
        return f"{Colors.CYAN(ValueError)}"

def status_decoder(status_code):
    status_codes = status_code.split(',')

    decoded_statuses = []
    for code in status_codes:
        code = code.strip()
        if  "all" in code:
            decoded_statuses.extend(["Q", "R", "H", "W", "E", "B", "F"])
        elif code in ("Q", "q", "queued", "Queued", "QUEUED"):
            decoded_statuses.append("Q")
        elif code in ("R", "r", "running", "Running", "RUNNING"):
            decoded_statuses.append("R")
        elif code in ("H", "h", "held", "Held", "HELD"):
            decoded_statuses.append("H")
        elif code in ("W", "w", "waiting", "Waiting", "WAITING"):
            decoded_statuses.append("W")
        elif code in ("E", "e", "exiting", "Exiting", "EXITING"):
            decoded_statuses.append("E")
        elif code in ("B", "b", "begun", "Begun", "BEGUN"):
            decoded_statuses.append("B")
        elif code in ("F", "f", "finished", "Finished", "FINISHED", "Failed", "failed", "FAILED"):
            decoded_statuses.append("F")
        else:
            raise ValueError(f"An error occurred: invalid status value provided: {code}")
    return decoded_statuses

def exit_code_decoder(exit_code):
    if exit_code == 0:
        return "Completed"
    elif exit_code == 1:
        return "Failed"
    elif exit_code in ("-24", "-25", "-28"):
        return f"Err CPUs {exit_code}"
    elif exit_code in ("-26", "-27"):
        return f"Err Memory {exit_code}"
    elif exit_code == "-29":
        return f"Err Walltime {exit_code}"
    else:
        return f"Err code {exit_code}"

def parse_qstat(args):
    try:
        result = subprocess.run(['qstat', '-f', '-F', 'json', '-x'], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

        if result.returncode != 0:
            print("Error running qstat:", result.stderr)
            exit(1)

        result_json = json.loads(result.stdout)

        jobs = []

        for jobId, jobInfo in result_json['Jobs'].items():
            job_id = jobId.split('.')[0]
            name = jobInfo['Job_Name']
            user = jobInfo['Job_Owner']
            status = jobInfo['job_state']
            queue = jobInfo['queue']
            comment = jobInfo.get('comment', '')
            create_time = datetime.strptime(jobInfo['ctime'], '%a %b %d %H:%M:%S %Y').strftime('%Y-%m-%d %H:%M:%S')
            walltime = jobInfo.get('resources_used', {}).get('walltime', 'N/A')
            allocated_time = jobInfo.get('Resource_List', {}).get('walltime', 'N/A')
            allocated_cpus = jobInfo.get('Resource_List', {}).get('ncpus', 'N/A')
            allocated_mem = jobInfo.get('Resource_List', {}).get('mem', 'N/A')
            allocated_node = jobInfo.get('exec_vnode', {}).split(':')[0][1:] if 'exec_vnode' in jobInfo else 'N/A'
            used_cput = jobInfo.get('resources_used', {}).get('cput', 'N/A')
            used_mem = jobInfo.get('resources_used', {}).get('mem', 'N/A')
            used_ncpus = jobInfo.get('resources_used', {}).get('ncpus', 'N/A')
            used_ngpus = jobInfo.get('resources_used', {}).get('ngpus', 'N/A')
            used_vmem = jobInfo.get('resources_used', {}).get('vmem', 'N/A')
            used_time = jobInfo.get('resources_used', {}).get('walltime', 'N/A')
            exit_status = jobInfo.get('Exit_status', 'N/A')
            
            used_cput_seconds = time_to_seconds(used_cput) if used_cput != 'N/A' else 'N/A'
            mem_efficiency = f"{(float(used_mem[:-2]) / float(allocated_mem[:-2]) * 100):.1f}%" if used_mem != 'N/A' and allocated_mem != 'N/A' else 'N/A'
            elapsed_seconds = time_to_seconds(used_time) if used_time != 'N/A' else 'N/A'
            allocated_seconds = time_to_seconds(allocated_time) if allocated_time != 'N/A' else 'N/A'
            time_efficiency = f"{(elapsed_seconds / allocated_seconds * 100):.1f}%" if elapsed_seconds not in [0, 'N/A'] and allocated_seconds != 'N/A' else 'N/A'
            expected_cpu_seconds = (elapsed_seconds * allocated_cpus) if elapsed_seconds not in [0, 'N/A'] and allocated_cpus != 'N/A' else 'N/A'
            cpu_efficiency = f"{(used_cput_seconds / expected_cpu_seconds * 100):.1f}%" if expected_cpu_seconds != 'N/A' and elapsed_seconds not in [0, 'N/A'] and allocated_cpus != 'N/A' else 'N/A'

            if status == "Q":
                if not comment:
                    message = "Queued"
                else:
                    parts = comment.split(":")
                    if len(parts) >= 3:
                        message = f"No {parts[2].strip()}"
                    else:
                        message = comment.strip()
            elif status == "R":
                message = "Running"
            elif exit_code_decoder:
                message = exit_code_decoder(exit_status)
            else:
                message = "N/A"

            jobs.append({
                "job_id": job_id,
                "name": name,
                "user": user,
                "status": status,
                "queue": queue,
                "message": message,
                "create_time": create_time,
                "walltime": walltime,
                "allocated_time": allocated_time,
                "allocated_cpus": allocated_cpus,
                "allocated_mem": allocated_mem,
                "allocated_node": allocated_node,
                "used_cput": used_cput,
                "used_mem": used_mem,
                "used_ncpus": used_ncpus,
                "used_ngpus": used_ngpus,
                "used_vmem": used_vmem,
                "used_time": used_time,
                "mem_efficiency": mem_efficiency,
                "cpu_efficiency": cpu_efficiency,
                "time_efficiency": time_efficiency,
                "allocated_time": allocated_time,
                "allocated_cpus": allocated_cpus,
                "allocated_mem": kb_to_gb(allocated_mem),
                "exit_status": exit_code_decoder(exit_status)
            })

        status = getattr(args, 'status', None) if args else None
        grep = getattr(args, 'grep', None) if args else None
        njobs  = getattr(args, 'njobs', None) if args else None
        jobs = filter_jobs(jobs, status=status, grep=grep, njobs=njobs)
        return jobs

    except Exception as e:
        print("An error occurred while parsing qstat:", str(e))