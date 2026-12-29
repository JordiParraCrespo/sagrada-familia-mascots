#!/bin/bash
# starts the scene server and waits until it answers (right after a restart of the machine that takes a while)
cd "$(dirname "$0")"
MALLOC_ARENA_MAX=4 MALLOC_MMAP_THRESHOLD_=131072 MALLOC_TRIM_THRESHOLD_=131072 MALLOC_MMAP_MAX_=1000000 nohup python3 srv.py > srv.log 2>&1 &
for i in $(seq 1 120); do sleep 1; echo "print('listening')" | curl -s --max-time 5 --data-binary @- http://127.0.0.1:8777/ 2>/dev/null | grep -q listening && exit 0; done
echo "the scene server does not answer"; exit 1
