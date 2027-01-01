# VORTEX NX roadmap

[Mariko regression register, release workflow and hardware acceptance](MARIKO-REGRESSIONS.md)


## P0 — source, packaging and recovery
- [x] Canonical project identity and layer framework.
- [x] Signed native ARM64 Kali rootfs and source validation CI demonstrated.
- [x] L4S kernel compile and experimental Hekate archive assembly demonstrated in CI.
- [ ] Pin every BSP revision and builder toolchain, inventory firmware origin/license/checksum, reproduce outputs.
- [ ] Independently rebuild/verify Hekate, ATF, U-Boot and board-specific boot script.
- [ ] Validate exact kernel/DT/module/firmware compatibility, initramfs and root handoff on a spare SD.
- [ ] Audit current Kali kernel ABI (modern systemd vs backported L4S); retain working BusyBox recovery until equivalent behavior is proven.
- [ ] Investigate historical watchdog, display and thermal warnings, FAT/ext4 consistency; never disable protection.

## P1 — drivers and system services
- [ ] SD, recovery, charging and stock thermal/fan behavior.
- [ ] Wi-Fi driver/firmware binding, persistent association and IP/DNS over reboot, USB Ethernet.
- [ ] SSH explicitly enabled locally with a unique user/key; root login prohibited.
- [ ] GPU/display/HDMI, touchscreen, Joy-Con, Bluetooth, audio, sensors, dock, suspend (last).
- [x] Read-only local status API prototype and unit tests.
- [ ] Native D-Bus adapters and policy-controlled actions with validation and bounded logs.

## P2 — LineXinBar
- [x] Remove XFCE from active package profile and add explicit LineXinBar staging contract.
- [x] Compile the pinned LineXinBar packages with the FFmpeg compatibility update and verify their hashes at image assembly.
- [x] Check the actual seatd binary path and system D-Bus access as kali in a disposable ARM64 build namespace.
- [x] Verify the packaged ramdisk and staged service contents after ext4 creation.
- [ ] Obtain KMS resources and a connected display, confirm GBM allocation and EGL rendering under the unprivileged user. Preserve CLI fallback.
- [ ] Verify libinput, seat and D-Bus on the Switch through a full session and return to tty.
- [ ] Manual graphical launch, frontend API integration; default graphical login only after hardware gates.

## P3 — TEST and release
- [ ] Verify deterministic manifests, signed archive/checksums, test clean boot/shutdown and rollback; SD-only.
- [ ] Publish permitted artifacts only after license and hardware evidence review.
- [ ] Stable release only after all blocking hardware and security gates pass.

See [STATUS](STATUS.md) for precise evidence and [FRAMEWORK](FRAMEWORK.md) for layer contracts.
