#!/bin/sh
# Apply a 33-byte 0x83 gamma to the running ANA38401 panel: gamma.sh "80 80 ... 00"
P=/sys/module/panel_samsung_ana38401/parameters/dcs
echo "39 83 $*" > $P && echo "15 b0 35" > $P && echo "39 b2 01" > $P
dmesg | grep "ana38401.*dcs" | tail -3 | cut -c30-
