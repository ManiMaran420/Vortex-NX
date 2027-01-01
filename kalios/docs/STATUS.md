# Engineering status — 2027-01-01
VORTEX NX is the canonical project. **Experimental, no newly assembled canonical image has been hardware-qualified.**

| Component | Status / evidence |
|---|---|
| Public source validation | PASS [run 53109345509](https://github.com/ManiMaran420/Vortex-NX/actions/runs/53109345509) |
| Native Kali ARM64 rootfs | PASS [run 53109345421](https://github.com/ManiMaran420/Vortex-NX/actions/runs/53109345421) |
| BSP inventory | PASS [run 53109345421](https://github.com/ManiMaran420/Vortex-NX/actions/runs/53109345421) (immutable upstream URLs and original hashes) |
| L4S kernel compile | PASS [run 51639614738](https://github.com/ManiMaran420/Vortex-NX/actions/runs/51639614738) |
| Candidate assembly | PASS [run 51640565523](https://github.com/ManiMaran420/Vortex-NX/actions/runs/51640565523); CI only, artifacts may have expired |
| Existing legacy Kali CLI | Owner previously observed BusyBox on 4.9 Mariko in separate test; not VORTEX NX L4S validation |
| Hekate / ATF / U-Boot | source/reference and packaging exists; source-reproducible stack not qualified end-to-end |
| Hardware | Wi-Fi, GPU, touch, charging, audio, Joy-Con, dock, thermal/fan, suspend, watchdog and clean shutdown not yet qualified |
| Backend/API | read-only prototype integrated into source builder; CI/runtime results pending |
| Frontend | LineXinBar compiled in previous separate development; canonical source build and live Wayland validation pending |
| Legacy TEST integration | Initial full assembly failed the reconstructed ext4 checksum; earlier build also reported filesystem counter inconsistencies. Do not flash either desktop artifact. A stricter detached-image filesystem check and verified splitter are under CI. |

Do not treat successful compilation, package inventory or filesystem assembly as a physical Switch boot. No production release or eMMC installation.

[Stack audit and acceptance gates](STACK-AUDIT.md)
