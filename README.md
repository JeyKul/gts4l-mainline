# Galaxy Tab S4 (SM-T835, gts4llte) on mainline Linux

Mainline Linux (v7.4-rc7) with Arch Linux ARM on the Samsung Galaxy Tab S4 LTE
(Snapdragon 835 / MSM8998). Booted from Samsung's S-Boot through
[uniLoader](https://github.com/JeyKul/uniLoader); no Android, no UEFI.

## Status

| Part | State |
|---|---|
| Boot | S-Boot → uniLoader → Linux (direct S-Boot load is misaligned and crashes) |
| Display | Native: msm DPU + dual DSI + ANA38401 panel driver, 2560x1600 command mode, 60 Hz, factory-calibrated gamma, brightness; KDE Plasma on the GPU |
| UFS storage | works |
| USB | peripheral: serial + NCM network; MUIC and PTN36502 redriver set up in stage 1 |
| Keys | power, volume up/down; Power+VolUp+VolDown (release) reboots to recovery |
| Touchscreen | STM FTS1BA90A |
| S Pen | Wacom W9019 |
| Battery | S2MU004 fuel gauge |
| GPU | Adreno 540 (FD540, Mesa), zap shader, SMMU capped to 2 banks (bank 2 is TrustZone)|
| CPU scaling | OSM + CPRh (SoMainline series, ported): little 300-1900 MHz, big 300-2361.6 MHz (boot cap 1881.6, 2361.6 in the performance profile; perfcl MEM-ACC level-3 SEQ 57/58/32 rewritten after OSM enable; Samsung TZ resets them); power profiles (gts4l-power + tuned-ppd: KDE switch, clock caps, board temperature limit) |
| Wi-Fi | WCN3990 (ath10k_snoc): modem (Samsung firmware) + IPA + diag-router + rmtfs (read-only) + tqftpserv; scans |
| Speakers | 4x TFA9896 (tfa989x, DSP off as stock) on TERT TDM, APR/q6 on the ADSP, UCM profile; no headset/mics yet |
| Not yet | cameras, sensors; panel high brightness mode |

## Layout

- `linux-patches/` kernel changes on top of v7.4-rc7 (board DTS, drivers)
- `gts4l.config` kernel config fragment on top of `defconfig`
- `mods.txt` modules stage 1 loads, in order
- `initramfs/init` stage 1: drivers, USB, then `switch_root` into the system on userdata
- `uniloader/gts4l.config` uniLoader settings (kernel copied to 0xa0800000)
- `rootfs/` Arch Linux ARM image builder (`mke2fs -d`, no root needed) and overlay
- `tools/` build, live flashing, I2C/devmem helpers, a host HTTP proxy for pacman over USB

## Boot image

v0 Android boot image: kernel = `uniLoader.gz` + board DTB, board `SRPRA17A005KU`,
page size 4096. After flashing `boot` from TWRP, clear byte 0 of `param`
(S-Boot's recovery flag), or the tablet boots TWRP again.

## Findings

- S-Boot loads the kernel at a non-2 MB-aligned address: the first IRQ then
  reports a kernel stack overflow. uniLoader copies it to an aligned address.
- The ANA38401 TCON clocks off the DSI clock lane: reset the panel with the lanes in LP-11 and force the
  HS clock only after (Samsung's dsi-lp11-init + tcon-clk-on-support). TE comes from GPIO 12 (mdp_vsync_e).
- mmcc-msm8998 lacked the byte interface dividers, which ran the DSI link at half rate.
- Gamma: default 0x83 values plus the panel's MTP offsets (Samsung smart dimming at 360 cd).
- Loading mmcc collapses the MDSS GDSC (power domain sync_state, no consumer): the
  framebuffer node now holds the MDSS/SMMU GDSCs and bus clocks.
- RAM is wiped by S-Boot, so pstore does not survive. Stage 1 can log raw to userdata.
- No PMI8998 on this board; BOB is still an RPM resource.
- TLMM GPIOs 10, 11, 41, 42 and 81-84 are TrustZone-locked; touching them hangs.
- The S2MU004 MUIC starts with D+/D- open: SW_CTRL (0xca) = 0x26 routes them to the SoC.
- L28 (touch AVDD) cannot do exactly 3.3 V; a voltage outside the steps makes the
  whole RPM regulator driver fail, and with it UFS and USB.

## License

Scripts: MIT. Kernel patches: GPL-2.0.
