# VORTEX NX legacy TEST integration

The first integrated TEST uses the existing Mariko 4.9.140-l4t+ source-built boot chain and matching modules/DT, not the unqualified newer L4S userspace combination. Preserve the proven recovery entry, boot prefix and root label (SWR-JAM is a boot compatibility identifier, not the OS identity). Kali ARM64 remains the only target userspace. Hekate SD install only, no internal eMMC, voltage, frequency or thermal changes.

The BSP audit now uses the immutable upstream snapshot fa7c837fb89a05c7f0cff82a5095b272e1d39997, restoring the removed package URL and correcting the firmware pool path; the original SHA256 pins remain mandatory. The modern L4S build remains a separate candidate, not an upgrade to an established stable release.

TEST acceptance: matching boot files and module release; native Kali ID and architecture; package database clean; LineXinBar binaries and session installed, libraries resolved, explicit manual launch; read-only JSON status API installed and smoke-tested; persistent Wi-Fi and SSH opt-in; verified recovery and split ext4 payload checksums. Restricted firmware and generated first-login credentials stay in an access-controlled build, never in the public repository. Live display, Wi-Fi, SSH, input, audio, thermal and shutdown require device testing.
