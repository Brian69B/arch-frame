# arch-frame

A Plymouth boot splash: a wireframe Arch logo spinning above still "archlinux"
lettering, on black.

![Preview](preview.gif)

## Install

For Arch and other mkinitcpio-based systems.

### 1. Get the requirements

```sh
sudo pacman -S --needed git plymouth
```

### 2. Download

```sh
git clone https://github.com/Brian69B/arch-frame.git
cd arch-frame
```

### 3. Check the boot settings (Skip if you already have a boot splash screen)

A standard Arch install doesn't set up Plymouth, so check both of these.

- `HOOKS` in `/etc/mkinitcpio.conf` needs `plymouth`, after `udev` or `systemd`
  and before any `encrypt` or `sd-encrypt` hook.
- The kernel command line needs `quiet splash`. Check with `cat /proc/cmdline`.

To add `quiet splash`, edit your boot loader's settings:

- **GRUB:** add it to `GRUB_CMDLINE_LINUX_DEFAULT` in `/etc/default/grub`, then
  run `sudo grub-mkconfig -o /boot/grub/grub.cfg`.
- **systemd-boot:** add it to the `options` line of your entry in
  `/boot/loader/entries/`.
- **Limine:** add it to the `cmdline:` line in `limine.conf`. If you use
  `limine-mkinitcpio-hook`, put this line in `/etc/default/limine` instead:

  ```sh
  KERNEL_CMDLINE[default]+=" quiet splash"
  ```

With another boot loader, add `quiet splash` to its kernel parameters and
regenerate its config if needed.

### 4. Run the installer

Pick one:

```sh
sudo ./install.sh            # 120 fps, about 620 MB of memory during boot
sudo ./install.sh 60         # 60 fps, about 355 MB
```

This copies the theme to `/usr/share/plymouth/themes`, selects it and rebuilds
the initramfs (and runs `limine-mkinitcpio` if you have it). The memory figures
were measured in a virtual screen.

### 5. Reboot

```sh
reboot
```

## Update

```sh
git pull
sudo ./install.sh            # or: sudo ./install.sh 60
```

## Uninstall

List the themes, switch to another one, then delete this one:

```sh
plymouth-set-default-theme -l
sudo plymouth-set-default-theme -R <name>
sudo rm -rf /usr/share/plymouth/themes/arch-frame /usr/share/plymouth/themes/arch-frame-60
```

If you use `limine-mkinitcpio-hook`, also run `sudo limine-mkinitcpio`.

## Layout

| Path | Contents |
|---|---|
| `theme/` | Plymouth scripts and images |
| `assets/model.json` | Logo points, colours and lines |
| `assets/*.glb`, `*.stl` | 3D model, and a thicker one for printing |
| `assets/archlinux_text*` | Lettering as SVG and PNG |
| `tools/` | Scripts that rebuild all of the above |

## Rebuild

```sh
sudo pacman -S blender python-numpy python-opencv python-pillow pngquant
python tools/build_model.py          # model.json -> GLB and STL
python tools/build_lettering.py      # -> SVG and PNG lettering
blender -b -P tools/render_turn.py   # -> build/turn_frames (slow)
python tools/build_theme.py          # -> theme/sharp
```

## Credits

Based on [Arch-Wireframe-Plymouth-Theme](https://github.com/dreamsmasher/Arch-Wireframe-Plymouth-Theme)
by [dreamsmasher](https://github.com/dreamsmasher), adapted from a render by
/u/RedPanda_UA.

Changes made in arch-frame (December 2026):

- Rebuilt the logo as a 3D model measured from the original frames, and rendered
  it at 240 frames per turn on black.
- Retraced the "archlinux" lettering as vector art.
- Wrote a new Plymouth script and installer.

## License

GNU General Public License v3.0, the same as the original theme. See
[LICENSE](LICENSE).

## Trademark

The Arch Linux name and logo are trademarks of Arch Linux. This is an unofficial
fan theme.
