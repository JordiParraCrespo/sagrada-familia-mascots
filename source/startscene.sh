#!/bin/bash
# the scene server from nothing, ready for pictures
cd "$(dirname "$0")"; pgrep -f "python3 srv.py" >/dev/null && { echo "it is running already"; exit 0; }
./srvstart.sh; ./rebuild2.sh > rebuild2.log 2>&1; tail -1 rebuild2.log; echo "SCENE READY $(date +%T)"
