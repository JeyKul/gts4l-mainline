#!/bin/sh
# tuned calls this with start or stop; gts4l-power does the work
case "$1" in start) exec /usr/local/sbin/gts4l-power set powersave ;; esac
exit 0
