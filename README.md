# arch-frame

A Plymouth boot splash: a wireframe Arch logo spinning above still "archlinux"
lettering, on black.

![Preview](preview.gif)

## Install

```sh
sudo ./install.sh            # 120 fps, about 620 MB of memory during boot
sudo ./install.sh 60         # 60 fps, about 355 MB
sudo ./install.sh original   # the frames from the original theme
```

The memory figures were measured in a virtual screen. Needs `plymouth`, the
`plymouth` hook in your mkinitcpio `HOOKS`, and `quiet splash` on the kernel
command line.

### CachyOS with Limine

CachyOS normally has Plymouth set up already, and the installer runs
`limine-mkinitcpio` for you. If no splash appears, check `cat /proc/cmdline`
for `splash`. If it is missing, add this to `/etc/default/limine` and run
`sudo limine-mkinitcpio`:

```sh
KERNEL_CMDLINE[default]+=" quiet splash"
```

### Other Arch setups

Add `plymouth` to `HOOKS` in `/etc/mkinitcpio.conf`, after `udev` or `systemd`
and before any `encrypt` hook. Add `quiet splash` to your boot loader's kernel
parameters, then run the installer.

### Going back

Pick another theme from `plymouth-set-default-theme -l`, then
`sudo plymouth-set-default-theme -R <name>` (on Limine, also run
`sudo limine-mkinitcpio`).

## Layout

| Path | Contents |
|---|---|
| `theme/` | Plymouth scripts and images |
| `assets/model.json` | Logo points, colours and lines |
| `assets/*.glb`, `*.stl` | 3D model, and a thicker one for printing |
| `assets/archlinux_text*` | Lettering as SVG and PNG |
| `tools/` | Scripts that rebuild all of the above except `theme/original` |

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
- Cropped the original frames and made their background transparent
  (`theme/original`).

## License

GNU General Public License v3.0, the same as the original theme. See
[LICENSE](LICENSE).

## Trademark

The Arch Linux name and logo are trademarks of Arch Linux. This is an unofficial
fan theme.
