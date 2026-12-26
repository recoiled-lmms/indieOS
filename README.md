# indieOS

A console-style gaming OS for indie games on x86_64 PCs. Turn it on and you are
in the [itch.io app](https://itch.io/app), fullscreen. Open the quick menu to
change Wi-Fi or volume, or drop into a normal desktop.

> **Status: early.** The configuration has not yet had a confirmed full ISO
> build or hardware test. Expect rough edges, and please report what you find.

indieOS is a community project. It is not affiliated with itch.io, Nintendo,
Valve or Debian.

## What you get

- **Game Mode** (default): Openbox running the unmodified itch app, relaunched
  if it closes, with the usual window shortcuts disabled.
- **Quick menu**: Wi-Fi, Bluetooth, volume, brightness, close game, Desktop Mode
  and power.
- **Desktop Mode**: Cinnamon, with a "Return to Game Mode" shortcut and the
  Calamares installer.
- **Gaming stack**: Wine (32 and 64-bit), winetricks, Lutris, GameMode,
  MangoHud and Vulkan drivers.
- **Base**: Debian sid with Linux 7.4 or newer.

| Action | Keyboard | Controller |
|---|---|---|
| Open quick menu | tap Super, or Ctrl+Alt+M | Home button |
| Move, choose, back | arrows, Enter, Esc | D-pad, A, B |

## Download

If this repository has published releases, get the ISO from **Releases**. If it
is split into parts, join and check it:

```sh
cat *.iso.part-* > indieos-amd64.hybrid.iso
sha256sum -c indieos-amd64.hybrid.iso.sha256
```

Write it to a USB stick. **This erases the target drive**, so check the device
name with `lsblk` first:

```sh
sudo dd if=indieos-amd64.hybrid.iso of=/dev/sdX bs=4M status=progress oflag=sync
```

You need a 64-bit PC with 4 GB of RAM or more. Turn Secure Boot off (it is
untested). Every boot starts in Game Mode.

## Build it

### On GitHub (no Linux machine needed)

1. Fork this repository.
2. Open your fork's **Actions** tab and enable workflows.
3. Choose **Build indieOS → Run workflow**.
4. When it finishes, download `indieos-iso` from the run page.

To publish a release from your fork, push a version tag:

```sh
git tag v0.1 && git push origin v0.1
```

### On your own machine

With Docker (the container runs with `--privileged`):

```sh
git clone <your-fork-url> indieos && cd indieos
bash build.sh
```

On Debian, without Docker:

```sh
sudo apt install live-build debootstrap
sudo bash build.sh --native
```

Allow about 30 GB of free disk space. The build downloads Debian packages and
the itch app, so it needs a network connection.

| Variable | Effect |
|---|---|
| `INDIEOS_DIST` | Debian suite to build (default `sid`; others are untested) |
| `INDIEOS_MIRROR` | Debian mirror URL |
<<<<<<< HEAD

With native builds, pass variables after `sudo`.
=======
| `INDIEOS_ALLOW_NO_SWITCH2=1` | Build even if the kernel lacks the Switch 2 USB driver |

With native builds, pass variables after `sudo`:
`sudo INDIEOS_ALLOW_NO_SWITCH2=1 bash build.sh --native`
>>>>>>> 1be7b7e1c192145d2f925c441f726ea19c2eb599

### Test in a virtual machine

```sh
bash test-qemu.sh          # UEFI if OVMF is installed
bash test-qemu.sh --disk   # adds a virtual disk for trying the installer
bash test-qemu.sh --bios   # legacy BIOS
```

A VM will not tell you much about game performance, Wi-Fi, Bluetooth or
brightness. Test those on real hardware.

## Modify your fork

### Where things live

```
auto/config                     live-build options and boot parameters
config/package-lists/           packages, grouped by role
config/hooks/normal/            scripts run inside the image during the build
config/includes.chroot/         files copied into the image (mirrors /)
scripts/generate_assets.py      wallpaper, boot splash, GRUB theme, icons
.github/workflows/build.yml     CI: checks, ISO build, releases
```

Paths below are under `config/includes.chroot/` unless they start with
`config/`, `auto/` or `scripts/`.

### Add or remove software

Put one package name per line in a `config/package-lists/*.list.chroot` file.
32-bit (`:i386`) packages go in `config/hooks/normal/0020-gaming.hook.chroot`,
because that hook enables multiarch first.

For anything that is not a Debian package, add a hook such as
`config/hooks/normal/0035-myapp.hook.chroot`. Hooks run in filename order.
Start with `set -e` so failures stop the build, and run `chmod +x` on it.

### Change the quick menu

Edit `usr/local/bin/indieos-overlay`. Entries are in `main_page`:

```python
self.button("Files", lambda: (self.dismiss(), spawn("nemo")))
```

Window rules and key bindings are in `etc/indieos/openbox/rc.xml`. To relax the
lockdown, delete the `<keybind>` lines that run `true`.

### Change the look

Edit colours and shapes in `scripts/generate_assets.py`, then regenerate and
commit the results (needs Python 3 and Pillow):

```sh
python3 scripts/generate_assets.py
```

CI does not run this script. It also **overwrites** the GRUB `theme.txt`, the
Plymouth files and the icons, so change those in the script, not by hand. Menu
colours are in the `CSS` block of the overlay, and installer colours are in
`etc/calamares/branding/indieos/branding.desc`. The cursor is set in several
places: search for `breeze_cursors`.

### Boot something other than itch

Change these together:

1. `config/hooks/normal/0030-itch.hook.chroot`: install your app.
2. `usr/local/bin/indieos-itch-watchdog`: the process match, launch command and
   window class.
3. `etc/indieos/openbox/rc.xml`: the window class in the `<application>` rules.
4. `usr/local/bin/indieos-overlay`: `close_game` protects the `itch` window.
5. `config/hooks/normal/9999-verify.hook.chroot`: it checks that itch installed.

### Change the live username

The name `gamer` appears in `auto/config`,
`etc/live/config.conf.d/indieos.conf`,
`etc/lightdm/lightdm.conf.d/50-indieos.conf` and
`usr/local/sbin/indieos-session-switch`. Change all four.

### Rename your distro

Please give a modified version its own name and artwork so users know which one
they have. Find every reference with:

```sh
grep -rniI indieos .
```

Start with `auto/config`, the Calamares branding folder, the asset script and
`etc/default/grub.d/indieos.cfg`. The `indieos-` file and folder names are
internal and can stay. If you do rename them, update every reference too,
including `etc/sudoers.d`, the systemd service and `branding: indieos` in
`etc/calamares/settings.conf`.

## Contributing

1. Fork, then make a branch for one change.
2. Build it and try it in QEMU or on hardware.
3. Open a pull request saying what you changed and how you tested it.

Pull requests run script checks and a full ISO build. GitHub may wait for a
maintainer to approve the run for first-time contributors.

Good first jobs: confirm a full build, test controllers and GPUs, test the
installer on UEFI and BIOS, add an on-screen keyboard for Wi-Fi passwords, and
test Secure Boot.

## Troubleshooting and known limits

- **Build failed:** download the `build-log` artifact (or open `build.log`) and
  search for `ERROR` or `E:`. Debian sid changes daily, so upstream package
  problems can break a build.
<<<<<<< HEAD
- **Switch 2 Pro Controller:** not guaranteed. The build only warns if the
  kernel lacks the `nintendo-switch2-usb` driver. To require it again, set
  `REQUIRE_SWITCH2=1` in `config/hooks/normal/0010-kernel.hook.chroot`.
  Bluetooth is not supported by Linux 7.4.
=======
- **`built without nintendo-switch2-usb`:** Debian's kernel lacks the driver.
  Set `INDIEOS_ALLOW_NO_SWITCH2=1`, or tick the box when running the workflow.
- **Switch 2 Pro Controller:** Linux 7.4 supports it over USB only, not
  Bluetooth.
>>>>>>> 1be7b7e1c192145d2f925c441f726ea19c2eb599
- **itch logs:** `~/.cache/indieos-itch.log`.
- **Not a security boundary:** text consoles still work and the live user has
  passwordless sudo.
- **Alt+F4 is blocked in games too.** Use "Close current game" in the menu.

## Licence

The files in this repository are MIT licensed (see `LICENSE`). Built images
also contain Debian packages, the itch app and non-free firmware, each under its
own licence. Check those before you redistribute an ISO.
