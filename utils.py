#!/usr/bin/python3

# Module: utils.py
# Author: Gabriel Silva
# Description: Common utility functions for better_qstat.


# Filter jobs based on status and grep string if provided
def filter_jobs(jobs, status=None, grep=None, job_id=None):
    status_code, status_name = status_decoder(status) if status else (None, None)
    jobs = [job for job in jobs if job["status"] == status_code] if status_code else jobs

    search_string = grep.lower() if grep else None
    jobs = [job for job in jobs if search_string in job["name"].lower()] if search_string else jobs

    normalized_job_id = job_id.split('.')[0] if job_id else None
    jobs = [job for job in jobs if job["job_id"] == normalized_job_id] if normalized_job_id else jobs
    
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

