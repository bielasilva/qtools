#!/usr/bin/python3

# Module: module_cancel.py
# Author: Gabriel Silva
# Description: A better way to cancel jobs using qdel, with support for job name patterns and user-specific cancellations.

import subprocess
from module_jobs import parse_qstat

def main(args):
    jobs = parse_qstat()
    
    status = {"Q": "Queued", "R": "Running", "H": "Held", "W": "Waiting", "E": "Exiting", "B": "Begun"}
    search_status = args.status.upper() if args.status else None
    jobs = [job for job in jobs if job["status"] == search_status] if search_status else jobs
    
    search_string = args.grep.lower() if args.grep else None
    jobs = [job for job in jobs if search_string in job["job_name"].lower()] if search_string else jobs
    
    if not jobs:
        print("No jobs found matching the specified criteria.")
        return
    else:
        print(f"Found {len(jobs)} job(s) matching the criteria. Status filter: {status.get(search_status, 'Any')}, Name filter: '{search_string if search_string else 'Any'}'.")
        for job in jobs:
            job_id = job["job_id"]
            job_name = job["job_name"]
            
            if args.dry_run:
                print(f"Would cancel job {job_id} ({job_name}).")
            elif args.force:
                cancel_job(job_id)
            else:
                confirm = input(f"Are you sure you want to cancel job {job_id} ({job_name})? (y/n/c): ")
                if confirm.lower() == 'y':
                    cancel_job(job_id)
                elif confirm.lower() == 'c':
                    print(f"Quitting cancellation process. No more jobs will be cancelled.")
                    break
                else:
                    print(f"Skipping cancellation of job {job_id} ({job_name}).")

def cancel_job(job_id):
    try:
        result = subprocess.run(['qdel', job_id], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        if result.returncode == 0:
            print(f"Successfully cancelled job {job_id}.")
        else:
            print(f"Error cancelling job {job_id}: {result.stderr}")
    except Exception as e:
        print(f"Exception occurred while cancelling job {job_id}: {str(e)}")