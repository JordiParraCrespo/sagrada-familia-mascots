#!/bin/bash
# after the development: the same views as last time, first the ones that changed the most, then phones;   ./finish45.sh
cd "$(dirname "$0")"; T(){ echo "== $1 $(date +%T)"; }
T "desktop, near views"; REST=2 ./views.sh r46 out desk beam@-50 beam@50 crown crown@90 crown@180 crown@-90 beam plaza@38
T "desktop, the other views"; REST=2 ./views.sh r46 out desk plaza plaza@-38 mason mason@-34 mason@34 facade@-50 city@180 city@-90 facade
T "phone"; ./phone.sh r46p
T "PICTURES READY"
