# Stack audit — 2027-01-01

[Mariko regression register, release workflow and hardware acceptance](MARIKO-REGRESSIONS.md)


**No production or hardware-qualified image has been established.** The corrected private legacy desktop TEST assembly now passed offline filesystem creation, metadata test, reconstructed 8 GiB SHA256 and artifact upload. The earlier failed/corrupt desktop artifacts remain rejected. The corrected artifact is a spare-SD TEST candidate, not physical boot evidence. The enhanced assembly has since passed the per-module ABI and exact boot-profile gate, plus the same offline filesystem and checksum checks. Physical boot is still pending.

## Findings and closure criteria

| Priority | Finding | Closure criterion |
|---|---|---|
| P0 | Mutable/in-use filesystem during final checking; actual reconstructed hash mismatch. Corrected by offline ext4 creation and independent split verification; exact original cause not independently proven. | PASS in corrected assembly: no writable loop device, offline check, exact chunks and matching reconstructed SHA256. Physical spare-SD test pending. |
| P1 | Two boot contracts: legacy recovery uses SWR-JAM and BusyBox; public L4S candidate uses SWR-KALI and systemd. | Keep profiles explicitly separate; no mixed kernel, DT, modules, initramfs or root label. Independently validate SD device selection. |
| P1 | Linux 4.9.140-l4t+ is the retained legacy compatibility baseline, not a fully maintained modern Kali kernel. | Pin and audit actual kernel configuration, module vermagic, signed userspace package snapshot, firmware ABI, and runtime syscall/service compatibility. Evaluate L4S migration separately. |
| P1 | Framebuffer console does not demonstrate DRM/KMS/GBM/EGL acceleration. Modern Mesa and the legacy NVIDIA driver stack may be incompatible. | Establish correct device nodes, seatd, non-root EGL/GBM renderer, touch and input, LineXinBar session, graceful fallback. |
| P1 | Wi-Fi PCIe enumeration and compiled drivers do not prove binding, firmware or NVRAM compatibility. | Collect modprobe, dmesg, iw, rfkill, DHCP/DNS and persistent reconnect evidence on device. SSH remains explicit opt-in. |
| P1 | Thermal, charging, watchdog, clean shutdown and suspend not validated. | Physical tests with unchanged safety limits, stop on temperature/fan/power instability. |
| P2 | vortex-status emits read-only local JSON; LineXinBar does not yet consume it as a native status/control surface. | Add a versioned frontend client, missing-data handling, permission boundaries and per-device runtime tests. Do not expose unrestricted root command execution. |
| P2 | Reused compiled inputs are pinned but older and artifact-dependent. Kali rolling packages may drift. | Reproducible source builds and manifests with explicit commit, package versions, artifact checksums and licensing; replace expired inputs with newly verified ones. |

A successful compilation or package inventory is not physical validation. Select one boot profile at a time; the SD-only safety policy remains in effect.
