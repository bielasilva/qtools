#!/usr/bin/python3

# Module: module/efficiency.py
# Author: Gabriel Silva
# Description: A better qstat parser that can handle PBS Pro outputs, and provides a more user-friendly interface for monitoring job statuses.

import subprocess, pydoc
import utils

def main(args):
    if args.help:
        from modules import help
        help.HelpMessage.efficiency()
    else:
        args.status = "F"  # Only show completed jobs for efficiency analysis
        display_efficiency(utils.parse_qstat(args))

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
        
        lines_to_print = []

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
        
        lines_to_print.append(display_header_top)
        lines_to_print.append(display_header)
        lines_to_print.append(display_separator)
        
        for job in jobs:
            display_line = f"{job['job_id']:<{job_id_width}} {job['name']:<{name_width}} {job['queue']:<{queue_width}} " \
                            f"{job['allocated_mem']:<{mem_width}} {utils.eff_color(job['mem_efficiency']):<{efficiency_width2}} " \
                            f"{job['allocated_cpus']:<{ncpus_width}} {utils.eff_color(job['cpu_efficiency']):<{efficiency_width2}} " \
                            f"{job['allocated_time']:<{walltime_width}} {utils.eff_color(job['time_efficiency']):<{efficiency_width2}} {job['exit_status']:<{exit_width}}"
            lines_to_print.append(display_line)
        
        mean_mem_efficiency = f"{(sum(float(job['mem_efficiency'].strip('%')) for job in jobs if job['mem_efficiency'] != 'N/A') / len(jobs)):.1f}%" \
                                    if any(job['mem_efficiency'] != 'N/A' for job in jobs) else 'N/A'
        mean_cpu_efficiency = f"{(sum(float(job['cpu_efficiency'].strip('%')) for job in jobs if job['cpu_efficiency'] != 'N/A') / len(jobs)):.1f}%" \
                                    if any(job['cpu_efficiency'] != 'N/A' for job in jobs) else 'N/A'
        mean_time_efficiency = f"{(sum(float(job['time_efficiency'].strip('%')) for job in jobs if job['time_efficiency'] != 'N/A') / len(jobs)):.1f}%" \
                                    if any(job['time_efficiency'] != 'N/A' for job in jobs) else 'N/A'
        
        
        mean_calcs = f"{'':<{job_id_width + name_width + queue_width + 2}} " \
                f"{'Mean':<{mem_width}} {utils.eff_color(mean_mem_efficiency):<{efficiency_width2}} " \
                f"{'':<{ncpus_width}} {utils.eff_color(mean_cpu_efficiency):<{efficiency_width2}} " \
                f"{'':<{walltime_width}} {utils.eff_color(mean_time_efficiency):<{efficiency_width2}}"
        
        lines_to_print.append(mean_calcs)
        lines_to_print.append("Green for >= 80%, Yellow for 50-79%, Red for < 50")
        lines_to_print.append("Requesting more resources than necessary increases the job wait time.")
        
        if len(lines_to_print) > 50:
            pydoc.pager("\n".join(lines_to_print))
        else:
            print("\n".join(lines_to_print))

    except ValueError:
        print("An error occurred while displaying queue information.")
        

