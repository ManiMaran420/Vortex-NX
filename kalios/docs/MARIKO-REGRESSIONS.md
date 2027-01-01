# Mariko V2 regression register and release workflow

Scope: legacy desktop TEST, public baseline 71fff47, private assembly 50655c6, run 53115772250. Earlier console observations are separate. A passed build cannot identify the owner's current symptom.

## Evidence and priorities

| Priority | Observed or reproducible issue | Remediation and acceptance |
|---|---|---|
| P0 historical | Initial flashing/stuck display. Earlier console selected SD p2 via SWR-JAM and reached PID 1 and tty1 twice. The console trace reported a previous PMIC watchdog reset, dirty FAT p1, framebuffer reservations of zero size, a host read timeout and an IMU probe failure. | Preserve recovery. Check spare card offline after backup. Capture new reset cause, kernel log, exact build ID, model and sensor enumeration. Do not infer a cause or disable watchdogs. |
| P0 historical | In-use filesystem validation, reconstructed split hash mismatch, BlueZ main.conf prompt and previous FFmpeg header incompatibility. | Retain offline ext4, chunk readback, native package configuration with backup and descriptor tests. Prior parity assembly passed. Retest after dependency changes. |
| P0 boot | Old regex missed an active third L4T entry. Equal assets alone do not prove authenticity. | Enforce exact staged profile names, reject linked entries and compare primary/recovery assets. Verify unpacked initramfs entry and the final archive. Stale entries already on a card remain outside CI. |
| P1 startup | Service umask 077 creates a private system bus directory on fresh /run. Single udev handshake can race startup and remain failed indefinitely. Loopback was never explicitly raised. | Require non-root system bus round trip, bounded readiness retries and explicit loopback setup. Verify in real BusyBox boot. |
| P1 drift | Changes to service scripts did not trigger image assembly. Older dispatch workflows expect different inputs. Public base rootfs and private TEST are different products. | Pin canonical commit once in private build, trigger on packaged sources, persist both revisions and read back installed files. Rebuild when promoting public changes. Retire obsolete dispatch routes on the TEST branch. |
| P1 network | Wi-Fi hardware, firmware, rfkill and reconnect after reboot are unproven. DHCP previously flushed all DHCP routes on an interface. SSH activation and host key rotation need target checks. | Limit cleanup to managed routes. Exercise wired priority, DNS, hotspot loss/rejoin, SSH opt-in and key-only reboot. Do not publish profiles, keys or first-boot passwords. |
| P1 graphics and input | udev 262.2 is newer than the upstream supported kernel baseline on 4.9. Legacy NVIDIA EGL may lack compositor-compatible GBM. Framebuffer, ELF checks and an audio card do not demonstrate acceleration or playback. | Check udev events, seat access, real renderer, touch, virtual keyboard, audio routes, Bluetooth HCI and Joy-Con pairing. Keep Mesa default, scoped vendor probe and manual desktop. |
| P1 prebuilt dependencies | Kernel, DT, boot firmware, recovery and LineXinBar are reused inputs. Rolling APT and expiring Actions artifacts prevent guaranteed reproduction. | Record hashes, versions and source runs. Archive authorized inputs privately before expiry, rebuild from reviewed pins and compare. Never substitute arbitrary boot files. |
| P2 integration | API and GTK launcher previously omitted runtime socket visibility. No native panel, NetworkManager or full systemd session in legacy mode. | Observe session prerequisites without privilege. Keep unavailable capabilities explicit. Validate portals, dock hotplug, audio, suspend and resume individually. |

## Ordered workflow

1. Reproduce in fixtures, update tests and review public source validation. Preserve Hekate → ATF → U-Boot → kernel/DT → initramfs → BusyBox as one profile. Keep the L4S SWR-KALI candidate separate.
2. Promote the reviewed public revision in the private TEST branch. Run Wi-Fi, SSH, DHCP, session, ABI and packaging tests, then inspect uploaded checksums and provenance. Never promote a partial artifact.
3. On a backed-up spare SD, remove stale launch ambiguity, confirm the intended label, build ID and PID 1. Check charging, temperature, fan and reset cause before sustained use. Require three cold boots and three clean shutdowns with no new filesystem errors.
4. Test wireless and wired leases, DNS and SSH across a reboot. Then test the non-root desktop, input, speaker/headphone switching and Bluetooth. Record actual renderer. Test dock and suspend separately after power checks.
5. Associate failures with exact logs and revision. Add a regression for each confirmed defect before another promotion. No production qualification until physical evidence is reviewed.

Upstream kernel requirements: https://github.com/systemd/systemd/blob/v262/README . Kernel backports may affect individual features. The version gap alone does not establish a crash.

## Follow-up evidence

- The earlier OpenSSH policy check misread the case of effective configuration keys. Current tests validate case-insensitive keys, exact values and duplicates. Prior FFmpeg 9.0 bindings also lacked enum variants required by the Kali headers. The successful package build used ffmpeg-next 9.1.0 and ffmpeg-sys-next 9.1.1.
- The previous hard-coded /usr/bin/seatd guard silently skipped the installed /usr/sbin/seatd. The private image now resolves seatd from trusted system directories, executes its version check, and verifies that the normal user can query system D-Bus. On a clean /run the bus directory is 0755 and supervisor state stays 0700. Neither check proves a target graphics session.
- The earlier IMU mismatch was followed by ST LSM6 detection. The earlier PCIe enumeration does not prove a live Wi-Fi interface. Confirm binding and firmware before editing the sensor tree or radio settings. Keep the historical display and thermal warnings open.
- [Pinned NVIDIA driver](https://github.com/CTCaer/switch-l4t-kernel-nvidia/blob/76e6d48970b451c242c20f298b8d63027836bb0b/drivers/gpu/drm/tegra_udrm/tegra_udrm_drv.c) defaults its modeset parameter off and advertises DRIVER_RENDER. Standard KMS support must be demonstrated separately. Do not assume changing this parameter supplies missing display support. Query CRTCs, connectors and connected outputs before testing LineXinBar. Check device access, GBM and EGL separately.
- The SD checker compares the trusted manifest against FAT before flashing. Its coverage excludes the running Hekate version, partition map, existing filesystem health and any changes after verification.
