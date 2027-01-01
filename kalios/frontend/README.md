# LineXinBar integration (no XFCE)
Source: https://github.com/ManiMaran420/LineXinBar, reviewed starting revision 50d1cb501393c729510caa227d327b6c4b03062c. A previous Kali ARM64 build needed ffmpeg-next 9.1.0 and ffmpeg-sys-next 9.1.1. Revalidate against current Kali, pin Cargo lock and native dependencies.

The desktop profile requires a locally reviewed bundle containing exactly one ARM64 lxb-compositor and lxb-desktop .deb, plus SHA256SUMS containing their two checksums. Set VORTEX_LXB_DIR to that directory and VORTEX_LXB_MANIFEST_SHA256 to the independently verified SHA256SUMS digest. The builder checks package architecture/name and checksum before copying files. Package signatures/source provenance and maintainer scripts must be independently reviewed before approval. A digest is not a signature. The CI default is console; desktop is not auto-built until its own verified build pipeline supplies this bundle.
 
No graphical autostart or root compositor. Validate stock cooling and DRM/GBM/EGL, input, seat and D-Bus before launching manually. Integration with the Vortex status API and privileged controls remains open.
