#!/usr/bin/python3

# Module: module/efficiency.py
# Author: Gabriel Silva
# Description: A better qstat parser that can handle PBS Pro outputs, and provides a more user-friendly interface for monitoring job statuses.

import json
import subprocess
from datetime import datetime

import utils

def main(args):
    if args.help:
        from modules import help
        help.HelpMessage.efficiency()
    else:
        display_efficiency(parse_qstat(args))

def parse_qstat(args):
    try:
        # Run the qstat command and capture the output
        # job_list= subprocess.run(["qselect", "-H"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        # result = subprocess.run(["qstat", "-f", "-F", "json", "-x"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        
        job_list = subprocess.run(
            ["qselect", "-H"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )

        if job_list.returncode != 0:
            print("Error running qselect:", job_list.stderr)
            exit(1)

        job_ids = job_list.stdout.split()

        result = subprocess.run(
            ["qstat", "-f", "-F", "json", "-x", *job_ids],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )

        if result.returncode != 0:
            print("Error running qstat:", result.stderr)
            exit(1)
        # Parse the JSON output from qstat
        result_json = json.loads(result.stdout)
        
        jobs = []
        
        for jobId in list(result_json['Jobs']):  # Limit to last n jobs for testing
            jobInfo = result_json['Jobs'][jobId]
            job_id = jobId.split('.')[0]
            name = jobInfo['Job_Name']
            queue = jobInfo['queue']
            used_cput = jobInfo.get('resources_used', {}).get('cput', 'N/A')
            used_mem = jobInfo.get('resources_used', {}).get('mem', 'N/A')
            used_ncpus = jobInfo.get('resources_used', {}).get('ncpus', 'N/A')
            used_ngpus = jobInfo.get('resources_used', {}).get('ngpus', 'N/A')
            used_vmem = jobInfo.get('resources_used', {}).get('vmem', 'N/A')
            used_time = jobInfo.get('resources_used', {}).get('walltime', 'N/A')
            allocated_time = jobInfo.get('Resource_List', {}).get('walltime', 'N/A')
            allocated_cpus = jobInfo.get('Resource_List', {}).get('ncpus', 'N/A')
            allocated_mem = jobInfo.get('Resource_List', {}).get('mem', 'N/A')
            allocated_node = jobInfo.get('exec_vnode', {}).split(':')[0][1:] if 'exec_vnode' in jobInfo else 'N/A'
            exit_status = jobInfo.get('Exit_status', 'N/A')
            
            used_cput_seconds = utils.time_to_seconds(used_cput) if used_cput != 'N/A' else 'N/A'
            mem_efficiency = f"{(float(used_mem[:-2]) / float(allocated_mem[:-2]) * 100):.1f}%" if used_mem != 'N/A' and allocated_mem != 'N/A' else 'N/A'
            elapsed_seconds = utils.time_to_seconds(used_time) if used_time != 'N/A' else 'N/A'
            allocated_seconds = utils.time_to_seconds(allocated_time) if allocated_time != 'N/A' else 'N/A'
            time_efficiency = f"{(elapsed_seconds / allocated_seconds * 100):.1f}%" if elapsed_seconds != 'N/A' and allocated_seconds != 'N/A' else 'N/A'
            expected_cpu_seconds = (elapsed_seconds * allocated_cpus) if elapsed_seconds != 'N/A' and allocated_cpus != 'N/A' else 'N/A'
            cpu_efficiency = f"{(used_cput_seconds / expected_cpu_seconds * 100):.1f}%" if expected_cpu_seconds != 'N/A' and elapsed_seconds != 'N/A' and allocated_cpus != 'N/A' else 'N/A'

            jobs.append({
                "job_id": job_id,
                "name": name,
                "queue": queue,
                "mem_efficiency": mem_efficiency,
                "cpu_efficiency": cpu_efficiency,
                "time_efficiency": time_efficiency,
                "allocated_time": allocated_time,
                "allocated_cpus": allocated_cpus,
                "allocated_mem": utils.kb_to_gb(allocated_mem),
                "exit_status": utils.exit_code_decoder(exit_status)
            })

        grep   = getattr(args, 'grep', None) if args else None
        njobs  = getattr(args, 'njobs', None) if args else None
        jobs = utils.filter_jobs(jobs, grep=grep)[-njobs:]
        return jobs
    
    except Exception as e:
        print("Error parsing qstat output:", str(e))
        exit(1)

def display_efficiency(jobs):
    try:
        window_width      = int(subprocess.getoutput('tput cols'))
        job_id_width      = 5
        queue_width       = 8
        efficiency_width1 = 6 
        efficiency_width2 = 17 # 6 for the efficiency value and 17 for the color codes
        mem_width         = 6
        walltime_width    = 10
        ncpus_width       = 6
        name_width        = 15
        exit_width        = 12
        max_name_length   = max(len(job["name"]) for job in jobs)
        
        total_fixed_width = job_id_width + queue_width + efficiency_width2 * 3 + mem_width + walltime_width + ncpus_width + exit_width + 10
        name_width = min(max_name_length + 2, window_width - total_fixed_width + 2)
        
        display_header_top = f"{'Job':<{job_id_width}} {'':<{name_width}} {'':<{queue_width}} " \
                            f"{'Alloc':<{mem_width}} {'Eff':<{efficiency_width1}} " \
                            f"{'Alloc':<{ncpus_width}} {'Eff':<{efficiency_width1}} " \
                            f"{'Alloc':<{walltime_width}} {'Eff':<{efficiency_width1}} {'Exit':<{exit_width}}"
        display_header = f"{'ID':<{job_id_width}} {'Name':<{name_width}} {'Queue':<{queue_width}} " \
                            f"{'Mem':<{mem_width}} {'Mem':<{efficiency_width1}} " \
                            f"{'CPUs':<{ncpus_width}} {'CPU':<{efficiency_width1}} " \
                            f"{'Time':<{walltime_width}} {'Time':<{efficiency_width1}} {'Status':<{exit_width}}"
        display_separator = f"{'-'* job_id_width} {'-'*name_width} {'-'*queue_width} " \
                            f"{'-'* mem_width} {'-'*efficiency_width1} " \
                            f"{'-'* ncpus_width} {'-'*efficiency_width1} " \
                            f"{'-'* walltime_width} {'-'*efficiency_width1} {'-'*exit_width}"
        
        print(display_header_top)
        print(display_header)
        print(display_separator)
        
        for job in jobs:
            display_line = f"{job['job_id']:<{job_id_width}} {job['name']:<{name_width}} {job['queue']:<{queue_width}} " \
                            f"{job['allocated_mem']:<{mem_width}} {utils.eff_color(job['mem_efficiency']):<{efficiency_width2}} " \
                            f"{job['allocated_cpus']:<{ncpus_width}} {utils.eff_color(job['cpu_efficiency']):<{efficiency_width2}} " \
                            f"{job['allocated_time']:<{walltime_width}} {utils.eff_color(job['time_efficiency']):<{efficiency_width2}} {job['exit_status']:<{exit_width}}"
            print(display_line)
        
        mean_mem_efficiency = f"{(sum(float(job['mem_efficiency'].strip('%')) for job in jobs if job['mem_efficiency'] != 'N/A') / len(jobs)):.1f}%" \
                                    if any(job['mem_efficiency'] != 'N/A' for job in jobs) else 'N/A'
        mean_cpu_efficiency = f"{(sum(float(job['cpu_efficiency'].strip('%')) for job in jobs if job['cpu_efficiency'] != 'N/A') / len(jobs)):.1f}%" \
                                    if any(job['cpu_efficiency'] != 'N/A' for job in jobs) else 'N/A'
        mean_time_efficiency = f"{(sum(float(job['time_efficiency'].strip('%')) for job in jobs if job['time_efficiency'] != 'N/A') / len(jobs)):.1f}%" \
                                    if any(job['time_efficiency'] != 'N/A' for job in jobs) else 'N/A'
        
        print(f"{'':<{job_id_width + name_width + queue_width + 2}} " \
                f"{'Mean':<{mem_width}} {utils.eff_color(mean_mem_efficiency):<{efficiency_width2}} " \
                f"{'':<{ncpus_width}} {utils.eff_color(mean_cpu_efficiency):<{efficiency_width2}} " \
                f"{'':<{walltime_width}} {utils.eff_color(mean_time_efficiency):<{efficiency_width2}}")
        
        print("Green for >= 80%, Yellow for 50-79%, Red for < 50")
        print("Requesting more resources than necessary increases the job wait time.")

    except ValueError:
        print("An error occurred while displaying queue information.")
        

