#!/bin/bash
# rebuilds the page's geometry and its untinted base copy
cd "$(dirname "$0")"; mkdir -p web/keep; cp web/out/{stone1,stone2,crew,blocks,far}.json web/keep/; cp web/man_geo.json web/keep/
nice python3 web5.py | tail -2 | cut -c1-300 && nice python3 web7.py | cut -c1-200 && cp web/out/{stone1,stone2,crew,blocks,far}.json web/base/; date +%T; echo geometry done
