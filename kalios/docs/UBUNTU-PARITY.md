# Ubuntu parity integration
Use verified package data, not an Ubuntu rootfs or Ubuntu apt sources. The immutable inventory maps the upstream Noble package index's inconsistent pool/noble/main paths to actual repository paths while retaining the index's original SHA256. The private legacy TEST consumes the reviewed subset below. Public CI uploads only package metadata and textual file/ELF inventory; never vendor binaries.
 
The private build checks selected R32.3.1 libraries and keeps the vendor prefix isolated. A local session supervises PipeWire and WirePlumber. Bluetooth and joycond require opt-in. The device manager handshake, audio routing and controller pairing still need target evidence. Current legacy 4.9 is not upstream-supported by systemd 262; don't claim it is fixed by compilation. No clock, thermal, charging or internal-storage modifications. 
 
Runtime graphics selection requires device-side EGL/GBM and input testing. The donor's proprietary userspace cannot be redistributed in public artifacts. Preserve the existing successful TEST as recovery.

## Reviewed integration
The pinned inventory confirmed the R32.3.1 vendor libraries, legacy libffi6 dependency, vendor libdrm alias, board UCM files, joycond and obsolete WirePlumber Lua. The staging tool now copies only the reviewed ARM64 shared objects and joycond into /opt/vortex/tegra, preserving notices, excluding the generic libdrm.so.2 alias and all global loader overrides. It adds board UCM config without overwriting existing Kali data. Dock/power scripts, broad udev rules, implicit Vulkan layer and old WirePlumber Lua are deliberately not activated. CUDA and vendor multimedia remain audit-only. The vendor prefix is private and opt-in for graphics tests.
