#!/usr/bin/python3

# Module: modules/cancel.py
# Author: Gabriel Silva
# Description: A better way to cancel jobs using qdel, with support for job name patterns and user-specific cancellations.

import subprocess
import utils
from modules.jobs import parse_qstat


def main(args):
    if args.help:
        from modules import help
        help.HelpMessage.queues()

    elif not any((args.job_id, args.grep, args.status)):
        print("Refusing to cancel jobs without a selector. Use --job-id, --grep, or --status to narrow the target set.")
        exit(1)

    else:
        jobs = parse_qstat()
        jobs = utils.filter_jobs(jobs, status=args.status, grep=args.grep, job_id=args.job_id)

        status_name = utils.status_decoder(args.status)[1] if args.status else 'Any'
        name_filter = args.grep if args.grep else 'Any'
        job_id_filter = args.job_id if args.job_id else 'Any'

        print(
            f"Found {len(jobs)} job(s) matching the criteria. "
            f"Job ID filter: '{job_id_filter}', Status filter: {status_name}, Name filter: '{name_filter}'."
        )

        # for job in jobs:
        #     job_id = job["job_id"]
        #     job_name = job["name"]
        #     status = job["status"]
        #     queue = job["queue"]
        #     print(f"- {job_id} | {job_name} | {status} | {queue}")

        dry_run_cancel(jobs) if args.dry_run else confirm_and_cancel(jobs, args.force)

def dry_run_cancel(jobs):
    for job in jobs:
        print(f"Would cancel job {job['job_id']} ({job['name']}).")
    
    exit(0)

def confirm_and_cancel(jobs, force=False):
    for job in jobs:
        job_id = job["job_id"]
        job_name = job["name"]
        if force:
            cancel_job(job_id)
        else:
            confirm = input(f"Are you sure you want to cancel job {job_id} ({job_name})? (y/n/c): ")
            if confirm.lower() == 'y':
                cancel_job(job_id)
            elif confirm.lower() == 'c':
                print("Quitting cancellation process. No more jobs will be cancelled.")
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
