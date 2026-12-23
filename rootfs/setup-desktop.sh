#!/bin/bash
# KDE Plasma (Wayland on simpledrm), user/user, on-screen keyboard
set -x
export http_proxy=http://172.16.43.2:3128 https_proxy=http://172.16.43.2:3128
pacman -Syu --noconfirm --needed phosh phoc squeekboard phosh-mobile-settings gnome-control-center gnome-console nautilus gnome-text-editor feedbackd xdg-desktop-portal-gnome plasma-desktop plasma-workspace sddm konsole dolphin plasma-keyboard plasma-nm plasma-pa pipewire-audio pipewire-alsa pipewire-pulse alsa-utils swh-plugins lsp-plugins-ladspa systemsettings kscreen breeze-gtk xdg-desktop-portal-kde noto-fonts mesa
useradd -m -G wheel,video,input,audio -s /bin/bash user 2>/dev/null; echo user:user | chpasswd
echo "%wheel ALL=(ALL:ALL) ALL" > /etc/sudoers.d/10-wheel
sync
echo DONE
