# Engineering status — 2027-01-01

[Mariko regression register, release workflow and hardware acceptance](MARIKO-REGRESSIONS.md)

VORTEX NX is the canonical project. **Experimental, no newly assembled canonical image has been hardware-qualified.**

| Component | Status / evidence |
|---|---|
| Public source validation | PASS [run 53135141281](https://github.com/ManiMaran420/Vortex-NX/actions/runs/53135141281) |
| Native Kali ARM64 rootfs | PASS [run 53135141307](https://github.com/ManiMaran420/Vortex-NX/actions/runs/53135141307) |
| BSP inventory | PASS [run 53135141307](https://github.com/ManiMaran420/Vortex-NX/actions/runs/53135141307) (immutable upstream URLs and original hashes) |
| L4S kernel compile | PASS [run 51639614738](https://github.com/ManiMaran420/Vortex-NX/actions/runs/51639614738) |
| Candidate assembly | PASS [run 51640565523](https://github.com/ManiMaran420/Vortex-NX/actions/runs/51640565523); CI only, artifacts may have expired |
| Existing legacy Kali CLI | Owner previously observed BusyBox on 4.9 Mariko in separate test; not VORTEX NX L4S validation |
| Hekate / ATF / U-Boot | source/reference and packaging exists; source-reproducible stack not qualified end-to-end |
| Hardware | Wi-Fi, GPU, touch, charging, audio, Joy-Con, dock, thermal/fan, suspend, watchdog and clean shutdown not yet qualified |
| Backend/API | read-only JSON API and versioned GTK status client implemented; device runtime pending |
| Frontend | LineXinBar compiled in previous separate development; a read-only status application is now registered for the LineXinBar launcher; live Wayland and native panel integration pending |
| Legacy TEST integration | Enhanced legacy desktop TEST assembly PASS: exact primary/recovery boot contract, all indexed kernel modules ARM64 ELF and matching vermagic, offline ext4 metadata and fsck, reconstructed 8 GiB SHA256, and artifact upload. The enhanced private artifact is eligible for spare-SD testing. Physical boot remains pending. |

Do not treat successful compilation, package inventory or filesystem assembly as a physical Switch boot. No production release or eMMC installation.

## Legacy image regression checks

The reviewed runtime revision is `4ef3e52`. The private build now runs a system D-Bus round trip as kali under an isolated ARM64 build namespace. It resolved seatd at `/usr/sbin/seatd`, retained private supervisor logs, unpacked the rebuilt initramfs, read the installed files back from the offline image and tested the compressed archive. The pre-flash manifest covers both profiles and the three installer chunks. The public ARM64 workflow builds the base filesystem separately. Use the private build-revisions.txt to identify the actual public and assembly revisions in any image.

[Stack audit and acceptance gates](STACK-AUDIT.md)
