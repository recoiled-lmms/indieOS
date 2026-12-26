# indieOS

A console-style indie gaming OS for x86_64 PCs: Debian sid, boots straight into
the itch.io app, with a Cinnamon desktop behind it.

**No ISO is included in this download.** The environment that wrote this repo
could not reach Debian or itch.io, so no image has been built or booted yet.
Treat the first build as the first real test.

## Get an ISO from GitHub

1. Create an empty repository and push this folder:
   ```sh
   git init -b main && git add -A
   git update-index --chmod=+x build.sh test-qemu.sh auto/*
   git commit -m "indieOS" && git remote add origin <your-repo-url>
   git push -u origin main
   ```
2. Open **Actions → Build indieOS ISO**. The push starts it.
3. Download the `indieos-iso` artifact. Push a tag (`git tag v1.0 && git push --tags`)
   to also publish a Release.

## Or build locally

```sh
bash build.sh              # Docker (needs --privileged), or: sudo bash build.sh --native
bash test-qemu.sh          # add --disk to try the installer
```

Allow about 30 GB of free space. To write a USB stick (this erases it):
`sudo dd if=indieos-amd64.hybrid.iso of=/dev/sdX bs=4M status=progress oflag=sync`

## Using it

| Action | Keyboard | Controller |
|---|---|---|
| Quick menu | tap Super, or Ctrl+Alt+M | Home button |
| Move / choose / back | arrows / Enter / Esc | D-pad / A / B |

The menu has Wi-Fi, Bluetooth, sound, brightness, close game, Desktop Mode and
power. In Desktop Mode use **Return to Game Mode** to go back, or **Install
indieOS** to install to a drive. Every reboot starts in Game Mode.

## Things to know

- **Switch 2 Pro Controller: USB cable only.** Linux 7.4 has no Bluetooth
  support for it. Other controllers pair over Bluetooth as usual.
- **Kernel.** The build uses Linux 7.4+ from sid, or from experimental while sid
  is older. It stops if Debian's kernel lacks `nintendo-switch2-usb`. To build
  anyway: `INDIEOS_ALLOW_NO_SWITCH2=1`, or tick the box when running the workflow.
- **Secure Boot** has not been tested. Turn it off for first boot.
- **Lockdown is for convenience, not security.** Alt+F4, F11 and similar are
  disabled, including inside games (use the menu's "Close current game").
  Switching to a text console with Ctrl+Alt+F3 still works, and the live user
  has passwordless sudo.
- **itch** is installed unmodified by itch.io's own installer into each user's
  `~/.itch`, so it keeps updating itself. It is copied into RAM on live boots,
  so use 4 GB of RAM or more.
- **Typing a Wi-Fi password** needs a keyboard.
- **Windows games** run through Wine; compatibility varies by game.
- Debian sid changes daily, so a build can fail because of an upstream package
  problem. `build.log` names the package.

## Layout

```
auto/                     lb config / build / clean
config/package-lists/     packages by role
config/hooks/normal/      kernel, Wine stack, itch, system setup, Plymouth, checks
config/includes.chroot/   session, menu, Openbox, Calamares, theming, artwork
scripts/generate_assets.py  regenerates all artwork
```

## Licence

MIT for this repository. Debian, itch and other software keep their own licences.
