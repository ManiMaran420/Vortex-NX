<div align="center">
  <img src="kalios/docs/branding/banner.svg" alt="VORTEX NX — Break the Boundaries." width="720">
  <h1>VORTEX NX</h1>
  <p><b>Native Kali Linux for Nintendo Switch V2 · Mariko / T210B01</b></p>
  <p><a href="kalios/docs/MARIKO-INSTALL.md">Install TEST</a> · <a href="https://manimaran420.github.io/Vortex-NX/#preview">Interactive desktop preview</a> · <a href="kalios/docs/STATUS.md">Development status</a> · <a href="kalios/docs/ROADMAP.md">Roadmap</a></p>
</div>

## About

VORTEX NX is an independent experimental ARM64 Kali Linux port for the Nintendo Switch V2 (HAC-001(-01), Mariko). It combines a Switch-specific boot chain and matched board support with native networking, a read-only local status API and the preinstalled LineXinBar Wayland desktop. No XFCE is included in the TEST image.

| Component | Legacy TEST configuration |
|---|---|
| Hardware | Nintendo Switch V2 / Mariko / Tegra T210B01 |
| Userspace | Native Kali ARM64 |
| Boot | Hekate → ATF → U-Boot → kernel/DT → initramfs |
| Kernel | Linux 4.9.140-l4t+; matched modules and firmware |
| Init | BusyBox PID 1; supervised services |
| Storage | SD FAT32 + ext4; 8 GiB root filesystem payload; root label SWR-JAM |
| Networking | WPA2 Wi-Fi, wired DHCP, DNS and opt-in SSH |
| Desktop | LineXinBar, seatd, D-Bus, PipeWire/WirePlumber |
| API | vortex-status and GTK status viewer, read-only |
| Release | TEST; physical hardware qualification pending |

## Interactive desktop experience

[Open the live VORTEX NX website and interactive desktop](https://manimaran420.github.io/Vortex-NX/). The [self-contained HTML source](docs/index.html) can also be downloaded and opened offline. Switch between Overview, Connectivity, Hardware, Terminal and About. Toggle simulated Wi-Fi/SSH and explore sample command output. The preview uses fictional values and cannot access or control real hardware. It illustrates the VORTEX NX experience; it is not an exact LineXinBar screenshot.

The website is published through GitHub Pages from `master:/docs`. See [website notes](docs/README.md).

## Current TEST download

The corrected private ARM64 image assembly passed on January 1, 2027.

| Package | Evidence |
|---|---|
| VORTEX-NX-Mariko-LineXinBar-PARITY-TEST | 706 MB compressed; 8 GiB ext4 payload |
| [Authorized download](https://github.com/ManiMaran420/Kali-Switch/actions/runs/53135978669/artifacts/18399519490) | Private GitHub Actions artifact; expires January 15, 2027 at 12:17 UTC |
| [Assembly verification](https://github.com/ManiMaran420/Kali-Switch/actions/runs/53135978669) | PASS: dependency closure, D-Bus as kali, module ABI, installed-file readback, split SHA256 and archive |
| [Component rebuild](https://github.com/ManiMaran420/Kali-Switch/actions/runs/53135691185) | ATF, U-Boot and kernel compiled separately; the image retains the earlier matched components |

Private links require authorized GitHub access. No public binary release is offered here. Never use an expired or incomplete artifact, and never publish the generated password or restricted vendor files.

## Installation

**Use an already Hekate-capable Mariko V2 and a backed-up spare microSD.** Partitioning wipes the spare card. Do not select or write internal eMMC.

1. Extract the downloaded outer ZIP. Read its INSTALL.md and verify SHA256SUMS against the inner 7z. Retain the generated login password privately.
2. In Hekate, prepare FAT32 (at least 16 GiB) and Linux (at least 16 GiB; 32 GiB preferred). Extract the inner archive to the FAT root.
3. Run the supplied read-only SD verifier on the staged FAT files. Review extra INIs or stale installer chunks before proceeding.
4. In Hekate select **Tools → Partition SD Card → Flash Linux**, then **More Configs → VORTEX NX (Mariko) TEST**.
5. Log in as **kali** using the artifact's generated password. Change it with `passwd` and collect the first-boot audit.

```bash
sudo mariko-audit
vortex-status
sudo mariko-wifi
sudo mariko-ssh setup
```

Check charging, thermal/fan behavior and graphics readiness before manually launching the desktop as kali:

```bash
vortex-kms-check
vortex-gpu-probe
mariko-desktop
```

[Full legacy TEST installation, checks and recovery](kalios/docs/MARIKO-INSTALL.md). The separate L4S developer candidate uses SWR-KALI and a different boot chain. [L4S build/install method](kalios/docs/INSTALL.md). Never mix profiles.

## Engineering status

| Verified in software / CI | Requires Switch V2 evidence |
|---|---|
| Source validation and ARM64 build | Three cold boots and orderly shutdowns |
| ATF, U-Boot and kernel compilation | Power, fan, thermal and charging behavior |
| Matched module ABI, boot profiles and ext4 | Wi-Fi firmware binding and persistent reconnection |
| Non-root D-Bus, packaged seatd path and installed-file checks | DRM/KMS, EGL and GBM, LineXinBar, input |
| Split payload checksum and archive test | Audio, Bluetooth, Joy-Con, HDMI, dock, suspend |

The legacy kernel is old, and current Kali services may require newer kernel interfaces. The NVIDIA render-oriented legacy driver does not prove a standard display path. The default desktop uses native Kali libraries; the isolated vendor EGL test is optional. No overclocking or automatic graphical startup is enabled.

## Development

- [Build guide](kalios/README.md) · [Architecture](kalios/docs/FRAMEWORK.md) · [BSP](kalios/docs/BSP.md)
- [Regression register](kalios/docs/MARIKO-REGRESSIONS.md) · [Roadmap](kalios/docs/ROADMAP.md) · [Status](kalios/docs/STATUS.md)
- [Ubuntu/Switchroot compatibility audit](kalios/docs/UBUNTU-PARITY.md) · [Legacy TEST integration](kalios/docs/LEGACY-TEST.md)
- [Upstream instructions (reference only)](kalios/docs/branding/UPSTREAM-README.md)

## Credits

Independent project, not an official Nintendo, Kali or Switchroot release. Forked from [theofficialgman/l4t-image-buildscripts](https://github.com/theofficialgman/l4t-image-buildscripts). Thanks to Switchroot, Linux4Switch, Kali Linux, OffSec, Hekate, NVIDIA, Debian, Ubuntu and all upstream contributors. [Attribution and licensing](kalios/docs/branding/NOTICE.md).
