#!/bin/sh
# Per second: frames sent to the panel (ping-pong done IRQs), GPU clock/load, CPU clocks, load
D=/sys/kernel/debug/dri/c901000.display-controller/debug/core_irq
G=/sys/class/devfreq/5000000.gpu
pp() { grep "0, 8\]" $D | sed -E 's/.*count:([0-9]+).*/\1/'; }
n=${1:-120}; last=$(pp)
while [ $n -gt 0 ]; do
	sleep 1; cur=$(pp)
	printf "%s fps=%s gpu=%sMHz load=%s little=%s big=%s la=%s\n" "$(date +%T)" $((cur - last)) \
		$(( $(cat $G/cur_freq) / 1000000 )) "$(cat $G/load 2>/dev/null | cut -d@ -f1)" \
		$(( $(cat /sys/devices/system/cpu/cpufreq/policy0/cpuinfo_cur_freq) / 1000 )) \
		$(( $(cat /sys/devices/system/cpu/cpufreq/policy4/cpuinfo_cur_freq) / 1000 )) \
		"$(cut -d' ' -f1 /proc/loadavg)"
	last=$cur; n=$((n - 1))
done
