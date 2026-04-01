#!/usr/bin/python3

# Module: module_queue.py
# Author: Gabriel Silva
# Description: A better qstat parser that can handle PBS Pro outputs, and provides a more user-friendly interface for monitoring job statuses.

import json
import subprocess
from datetime import datetime

def main(args):
    if args.help:
        from modules.help import HelpMessage
        HelpMessage.queues()
    else:
        display_queues(parse_qstat())

def parse_qstat():
    try:
        # Run the qstat command and capture the output
        result= subprocess.run(['qstat', '-Q', '-f', '-F', 'json'], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        
        if result.returncode != 0:
            print("Error running qstat:", result.stderr)
            exit(1)
        
        # Parse the JSON output from qstat
        result_json = json.loads(result.stdout)
        
        queues = {}
        
        for queueId, queueInfo in result_json['Queue'].items():
            queue_name     = queueId
            max_ncpus      = queueInfo.get('resources_max',      {}).get("ncpus", 'N/A')
            max_mem        = queueInfo.get('resources_max',      {}).get("mem", 'N/A')
            max_walltime   = queueInfo.get('resources_max',      {}).get("walltime", 'N/A')
            min_ncpus      = queueInfo.get('resources_min',      {}).get("ncpus", 'N/A')
            min_mem        = queueInfo.get('resources_min',      {}).get("mem", 'N/A')
            min_walltime   = queueInfo.get('resources_min',      {}).get("walltime", 'N/A')
            total_ncpus    = queueInfo.get('resources_assigned', {}).get("ncpus", 'N/A')
            total_mem      = queueInfo.get('resources_assigned', {}).get("mem", 'N/A')
            total_walltime = queueInfo.get('resources_assigned', {}).get("walltime", 'N/A')
            state_count    = queueInfo.get('state_count',        {}).split(" ")
            jobs_transit   = state_count[0].split(":")[1]
            jobs_queued    = state_count[1].split(":")[1]
            jobs_held      = state_count[2].split(":")[1]
            jobs_waiting   = state_count[3].split(":")[1]
            jobs_running   = state_count[4].split(":")[1]
            jobs_exiting   = state_count[5].split(":")[1]
            jobs_begun     = state_count[6].split(":")[1]

            queues[queue_name] = {"max_ncpus": max_ncpus, "max_mem": max_mem, "max_walltime": max_walltime,
                                    "min_ncpus": min_ncpus, "min_mem": min_mem, "min_walltime": min_walltime,
                                    "total_ncpus": total_ncpus, "total_mem": total_mem, "total_walltime": total_walltime,
                                    "jobs_transit": jobs_transit, "jobs_queued": jobs_queued, "jobs_held": jobs_held,
                                    "jobs_waiting": jobs_waiting, "jobs_running": jobs_running, "jobs_exiting": jobs_exiting, "jobs_begun": jobs_begun}
        return queues
    
    except Exception as e:
        print("Error parsing qstat output:", str(e))
        exit(1)

def display_queues(queues, minimal=False, sort_field="queue_name"):
    try:
        window_width    = int(subprocess.getoutput('tput cols'))
        queue_width     = 15
        ncpus_width     = 5
        mem_width       = 10
        walltime_width  = 12
        state_width     = 8
        
        total_width = queue_width + ncpus_width + mem_width + walltime_width + 7 * state_width
        
        if total_width > window_width:
            state_width     = 3
            total_width = queue_width + ncpus_width + mem_width + walltime_width + 7 * state_width
            if total_width > window_width:
                print("Window too small to display queue information properly. Please resize your terminal.")
            else:
                display_header = f"{'Queue Name':<{queue_width}} {'CPUs':<{ncpus_width}} " \
                                f"{'Mem':<{mem_width}} {'Walltime':<{walltime_width}} " \
                                f"{'T':<{state_width}} {'Q':<{state_width}} " \
                                f"{'H':<{state_width}} {'W':<{state_width}} {'R':<{state_width}} " \
                                f"{'E':<{state_width}} {'B':<{state_width}}"
        else:
            display_header = f"{'Queue Name':<{queue_width}} {'CPUs':<{ncpus_width}} {'Mem':<{mem_width}} {'Walltime':<{walltime_width}} " \
                            f"{'Transit':<{state_width}} {'Queued':<{state_width}} " \
                            f"{'Held':<{state_width}} {'Waiting':<{state_width}} {'Running':<{state_width}} " \
                            f"{'Exiting':<{state_width}} {'Begun':<{state_width}}"
                            
        
        print(display_header)
        
        for queue_name, info in queues.items():
            if info['min_mem'] != 'N/A':
                    info['max_mem'] = f"{info['min_mem'][:-2]}-{info['max_mem']}"
            
            display_line = f"{queue_name:<{queue_width}} {info['max_ncpus']:<{ncpus_width}} {info['max_mem']:<{mem_width}} " \
                           f"{info['max_walltime']:<{walltime_width}} {info['jobs_transit']:<{state_width}} {info['jobs_queued']:<{state_width}} " \
                           f"{info['jobs_held']:<{state_width}} {info['jobs_waiting']:<{state_width}} {info['jobs_running']:<{state_width}} " \
                           f"{info['jobs_exiting']:<{state_width}} {info['jobs_begun']:<{state_width}}"
            print(display_line)

    except ValueError:
        print("An error occurred while displaying queue information.")