# Install VORTEX NX — legacy Mariko TEST

This guide applies to the corrected TEST artifact from January 1, 2027. It is an experimental SD-only image for Nintendo Switch V2 HAC-001(-01) Mariko. The physical boot and desktop of this image have not been qualified. Preserve your working SD and internal storage.

## Prepare

- Switch V2 already capable of launching a compatible Hekate version using your existing setup.
- A separate backed-up microSD with room for at least 16 GiB FAT32 and 16 GiB Linux (32 GiB Linux recommended).
- PC with archive extraction, Python 3 for verification, and a USB keyboard for first boot.

Download the [authorized TEST artifact](https://github.com/ManiMaran420/Kali-Switch/actions/runs/53135978669/artifacts/18399519490) (private, 706 MB, expires January 15, 2027 at 12:17 UTC). Extract the outer ZIP. Verify the inner archive against its SHA256SUMS from the same directory.

Linux:

```sh
sha256sum --strict -c SHA256SUMS
```

Windows PowerShell:

```powershell
Get-FileHash -Algorithm SHA256 .\VORTEX-NX-Mariko-desktop-TEST.7z
Get-Content .\SHA256SUMS
```

Compare the two SHA256 values exactly. Keep FIRST-BOOT-PASSWORD.txt private on the PC. Never copy it to FAT or publish it. Read the included INSTALL.md, BUILD-STATUS.txt and build-revisions.txt.

## Hekate installation

1. Back up the entire spare SD and verify the intended card. Partitioning erases the selected card. Prepare its FAT32 and Linux partitions using Hekate's SD partition manager. Do not select internal eMMC.
2. Extract **only the inner 7z** into the FAT32 root of the spare card. The expected staged layout includes:

```text
bootloader/ini/kali-native-v2.ini
bootloader/ini/kali-console.ini
switchroot/kali-native-v2/
switchroot/kali-console/
switchroot/install/l4t.00
switchroot/install/l4t.01
switchroot/install/l4t.02
```

3. From the extracted outer archive directory, run the supplied verifier. On Windows, replace E:/ with the actual FAT drive:

```powershell
py -3 verify-mariko-sd.py E:/ boot-rootfs.sha256
```

Linux example (substitute the actual FAT mount point):

```sh
python3 verify-mariko-sd.py /media/user/VORTEX boot-rootfs.sha256
```

Review unexpected files and checksum errors before flashing. This verifier checks file contents, not partition layout or card health. Safely eject.

4. In Hekate, select Tools → Partition SD Card → Flash Linux. This overwrites the selected SD Linux partition. Stop if the split payload is rejected or storage identity is unclear.
5. Choose More Configs → VORTEX NX (Mariko) TEST. Login as kali with the newly generated password in the outer artifact, and change it:

```bash
passwd
cat /etc/vortex-release
cat /etc/os-release
uname -r
sudo mariko-audit
vortex-status
```

Expected kernel 4.9.140-l4t+, BusyBox init, and legacy root label SWR-JAM. Compare both revisions with build-revisions.txt.

## Wi-Fi and SSH

```bash
sudo mariko-wifi
sudo mariko-wifi status
sudo mariko-ssh setup
ip -br -4 addr
```

Use a WPA2-Personal network for this TEST. Saved Wi-Fi settings persist across native boots. Disable autoconnect with `sudo mariko-wifi auto off`. SSH is disabled until explicitly configured. Choose a unique password or provision a public key; key-only mode is available via `sudo mariko-ssh key-only`. On the same reachable LAN, use Windows PowerShell or Linux terminal:

```bash
ssh kali@SWITCH_IP
```

Replace SWITCH_IP with the actual device address. Do not expose SSH to the Internet. Allow a new host key only after checking its fingerprint locally. Use USB Ethernet if hotspot isolation prevents LAN connectivity.

## LineXinBar

Verify that temperature, cooling and charging are healthy before extended use. Run the following at a local TTY **as kali**, without sudo:

```bash
vortex-kms-check
vortex-gpu-probe
mariko-desktop
```

Proceed only if the KMS query reports a usable connected output and the graphics probe is satisfactory. If checks fail, keep the console and collect diagnostics. The isolated NVIDIA EGL experiment is available through `vortex-gpu-probe --nvidia` and `mariko-desktop --nvidia-test`. Legacy graphics compatibility is unverified. The desktop is preinstalled and manual-launch only. The VORTEX NX Status application is read-only.

## Recovery and reporting

- Boot **Kali Mariko kali-console** for independent console recovery on the same legacy profile, or restore your known-good SD.
- Run `sudo mariko-audit`; review `/var/log/mariko-native-v2.txt` privately. Failed boot logs on FAT: `kali_native_v2_boot.log` and `kali_native_v2_probe.log`, if created.
- Do not share passwords, SSH private keys, Wi-Fi secrets or device identifiers. Do not run filesystem repair on mounted filesystems.
- Shutdown with `sudo /bin/busybox poweroff` before removing the SD. No thermal, charging, clock or internal eMMC changes.
- Required acceptance includes clean boots/shutdowns, fan and thermal checks, network persistence, SSH, GPU rendering, audio, input, Bluetooth, dock and suspend. See [regression register](MARIKO-REGRESSIONS.md).

The separate [L4S developer candidate](INSTALL.md) uses SWR-KALI, different boot assets and systemd. The legacy instructions do not apply to it.
