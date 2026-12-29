#!/bin/bash
# four workers; each takes the next line of jobs.txt that nobody has taken. The list may be changed while it runs. Ends when the file STOP exists.
w(){ while [ ! -f STOP ]; do l=$( ( flock 8; while read -r a; do n=${a%% *}; n=${n#name=}; [ -n "$n" ] && [ ! -e r/$n.take ] && { touch r/$n.take; echo "$a"; break; }; done < jobs.txt ) 8>q.lock ); [ -z "$l" ] && { sleep 5; continue; }; ./one.sh $l; done; }
for i in 1 2 3 4; do w & done; wait
