#!/usr/bin/python3

# Module: modules/nodes.py
# Author: Gabriel Silva
# Description: A better qstat parser that can handle PBS Pro outputs, and provides a more user-friendly interface for monitoring job statuses.

import json
import subprocess
from datetime import datetime

def main(args):
    
    print("Nodes module is under development and not yet implemented.\n")
    exit(0)
    
    if args.help:
        from modules import help
        help.HelpMessage.queues()
    else:
        parse_pbsnodes()
    # display_queues(parse_pbsnodes())

def parse_pbsnodes():
    try:
        # Run the pbsnodes command and capture the output
        result= subprocess.run(['pbsnodes', '-a', '-F', 'json'], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        
        if result.returncode != 0:
            print("Error running pbsnodes:", result.stderr)
            exit(1)
        
        # Parse the JSON output from pbsnodes
        result_json = json.loads(result.stdout)
        
        
        pbs_server = result_json.get("pbs_server", "N/A")
        nodes = {}
        
        for nodeId, nodeInfo in result_json['nodes'].items():
            node_name     = nodeId
            mom      = nodeInfo.get("Mom", 'N/A')
            ntype    = nodeInfo.get("ntype", 'N/A')
            state   = nodeInfo.get("state", 'N/A')
            pcpus   = nodeInfo.get("pcpus", 'N/A')
            comment  = nodeInfo.get("comment", 'N/A')
            resv_enabled = nodeInfo.get("resv_enabled", 'N/A')
            resources_available = nodeInfo.get("resources_available", {})
            arch = resources_available.get("arch", 'N/A')
            host = resources_available.get("host", 'N/A')
            hpmem = resources_available.get("hpmem", 'N/A')
            mem = resources_available.get("mem", 'N/A')
            ncpus = resources_available.get("ncpus", 'N/A')
            Qlist = resources_available.get("Qlist", 'N/A')
            vmem = resources_available.get("vmem", 'N/A')
            vnode = resources_available.get("vnode", 'N/A')
            vntype = resources_available.get("vntype", 'N/A')
            accelerator_memory = resources_available.get("accelerator_memory", 'N/A')
            hbmem = resources_available.get("hbmem", 'N/A')
            naccelerators = resources_available.get("naccelerators", 'N/A')
            ngpus = resources_available.get("ngpus", 'N/A')
            swap = resources_available.get("swap", 'N/A')
            avx512 = resources_available.get("avx512", 'N/A')
            chiparch = resources_available.get("chiparch", 'N/A')
            chipman = resources_available.get("chipman", 'N/A')
            cpuchip = resources_available.get("cpuchip", 'N/A')
            vecarch = resources_available.get("vecarch", 'N/A')
            gpuarch = resources_available.get("gpuarch", 'N/A')
            gpuname = resources_available.get("gpuname", 'N/A')
            gputype = resources_available.get("gputype", 'N/A')
            numaset = resources_available.get("numaset", 'N/A')
            
            print(node_name)
            print(Qlist)
            print(vnode)
            print(numaset)
            print("\n")
            


            # nodes[node_name] = {"max_ncpus": max_ncpus, "max_mem": max_mem, "max_walltime": max_walltime,
            #                         "min_ncpus": min_ncpus, "min_mem": min_mem, "min_walltime": min_walltime,
            #                         "total_ncpus": total_ncpus, "total_mem": total_mem, "total_walltime": total_walltime,
            #                         "jobs_transit": jobs_transit, "jobs_queued": jobs_queued, "jobs_held": jobs_held,
            #                         "jobs_waiting": jobs_waiting, "jobs_running": jobs_running, "jobs_exiting": jobs_exiting, "jobs_begun": jobs_begun}
        return nodes
    
    except Exception as e:
        print("Error parsing pbsnodes output:", str(e))
        exit(1)

def display_queues(queues, minimal=False, sort_field="queue_name"):
    try:
        window_width    = int(subprocess.getoutput('tput cols'))
        queue_width     = 15
        ncpus_width     = 10
        mem_width       = 10
        walltime_width  = 15
        state_width     = 8
        
        display_header = f"{'Queue Name':<{queue_width}} {'CPUs':<{ncpus_width}} {'Mem':<{mem_width}} {'Walltime':<{walltime_width}}" \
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