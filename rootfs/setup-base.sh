#!/bin/bash
# Run on the tablet (as root) with the host proxy up: tools/proxy.py
set -x
export http_proxy=http://172.16.43.2:3128 https_proxy=http://172.16.43.2:3128
sed -i "s/^CheckSpace/#CheckSpace/" /etc/pacman.conf
pacman-key --init
pacman-key --populate archlinuxarm
pacman -Rdd --noconfirm linux-aarch64 mkinitcpio || true
pacman -Syu --noconfirm
pacman -S --noconfirm --needed sudo vim htop i2c-tools evtest usbutils git base-devel wget rsync tmux python
sync
echo DONE
