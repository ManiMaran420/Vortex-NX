# VORTEX NX native Kali engineering framework
Target: HAC-001(-01), T210B01 Mariko, arm64, SD-only. Native means Kali runs directly as the Linux userspace, not Ubuntu with Kali tools, Android or a runtime chroot. The original bootloader is not replaced on internal storage.

```mermaid
flowchart TD
 H[Hekate / L4T loader] --> A[ARM Trusted Firmware BL31]
 A --> U[U-Boot BL33 + boot script]
 U --> K[Mariko kernel + DTB + initramfs]
 K --> D[Matched modules + board firmware]
 K --> R[Signed Kali ARM64 rootfs]
 D --> S[Kernel interfaces]
 R --> B[Init + network + power + input + audio services]
 S --> B
 B --> API[Local Vortex status API + authorized adapters]
 API --> F[LineXinBar Wayland frontend]
```

| Layer / contract | Existing implementation | Next acceptance |
|---|---|---|
| Hekate / FAT32 | config/hekate-kalios.ini | target version, separate entry, eMMC off, recovery intact |
| ATF/U-Boot | pinned BSP extraction; upstream sources | independent source builds, boot script and exact firmware ABI |
| Kernel | scripts/build-l4s-kernel.sh, config/l4s-sources.tsv | compare modern backports vs proven legacy recovery; verify config, kernel/module ABI and board DT |
| Driver/firmware | scripts/prepare-upstream-bsp.py and validate-bsp.py | real device binding and firmware/NVRAM, GPIO, clocks, input, Wi-Fi, GPU, cooling |
| Initramfs | files/initramfs-init, scripts/build-initramfs.sh | unique SD label and root selection, switch_root, clean failure |
| Native Kali | scripts/build-rootfs.sh; signed Kali repositories | architecture, package manifest, no Ubuntu packages, stable init ABI |
| Services | systemd/NM candidate on L4S; legacy BusyBox recovery is separate | runtime compatibility; persistent Wi-Fi, SSH key-only opt-in, shutdown |
| Backend/API | files/vortex-status (v1 read-only JSON) | native D-Bus service adapters, privilege boundaries and readiness; no unrestricted root command endpoint |
| Frontend | frontend/README.md and staged reviewed ARM64 packages | actual LineXinBar compositor, seat/input/EGL/DRM, safe local session |
| Packaging | pack-bsp.sh / make-hekate-image.sh | exact checksums, licenses, SD-only, recovery and signed TEST build |

### Upstream
- Hekate: https://github.com/CTCaer/hekate
- Switchroot bootstack: https://gitlab.com/switchroot/bootstack/documentation
- ATF: https://gitlab.com/switchroot/bootstack/switch-atf
- U-Boot: https://gitlab.com/switchroot/bootstack/switch-uboot
- Linux4Switch: https://gitlab.com/l4t-community/kernel/l4t-kernel-build-scripts
- Mariko DT: https://github.com/CTCaer/switch-l4t-platform-t210-nx
- Kali ARM build: https://gitlab.com/kalilinux/build-scripts/kali-arm
- LineXinBar: https://github.com/ManiMaran420/LineXinBar

No third-party firmware binaries or private credentials are imported by this framework update. The original fork files are not changed. Review redistribution rights before publishing any assembled boot firmware.
