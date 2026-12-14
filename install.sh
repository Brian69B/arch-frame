#!/bin/sh
# Usage: sudo ./install.sh            sharp version, 120 fps
#        sudo ./install.sh 60         sharp version, 60 fps, half the memory
#        sudo ./install.sh original   your original frames
set -eu
here=$(cd "$(dirname "$0")" && pwd)/theme
choice=${1:-120}

case $choice in
    120)      name=arch-frame;          src=sharp ;;
    60)       name=arch-frame-60;       src=sharp ;;
    original) name=arch-frame-original; src=original ;;
    *) echo "usage: $0 [120|60|original]" >&2; exit 1 ;;
esac

[ "$(id -u)" = 0 ] || { echo "Please run with sudo." >&2; exit 1; }
command -v plymouth-set-default-theme >/dev/null ||
    { echo "Plymouth is not installed: sudo pacman -S plymouth" >&2; exit 1; }

[ -f "$here/$src/frame-0.png" ] || { echo "Missing images in $here/$src" >&2; exit 1; }

dest=/usr/share/plymouth/themes/$name
rm -rf "$dest"
mkdir -p "$dest"

if [ "$choice" = 60 ]; then
    i=0
    while [ $i -lt 120 ]; do
        cp "$here/$src/frame-$((i * 2)).png" "$dest/frame-$i.png"
        i=$((i + 1))
    done
    cp "$here/$src/text.png" "$dest/"
    sed -e 's/^FRAMES = 240;/FRAMES = 120;/' -e 's/^RATE   = 120;/RATE   = 60;/' \
        "$here/$src/theme.script" > "$dest/$name.script"
else
    cp "$here/$src/"*.png "$dest/"
    cp "$here/$src/theme.script" "$dest/$name.script"
fi

cat > "$dest/$name.plymouth" <<END
[Plymouth Theme]
Name=$name
Description=Spinning Arch wireframe logo
ModuleName=script

[script]
ImageDir=$dest
ScriptFile=$dest/$name.script
END

plymouth-set-default-theme -R "$name"
# Limine setups (e.g. CachyOS) need their own rebuild
if command -v limine-mkinitcpio >/dev/null; then
    limine-mkinitcpio
fi
echo "Installed and selected: $name"

if ! grep -qs '^HOOKS=.*plymouth' /etc/mkinitcpio.conf /etc/mkinitcpio.conf.d/*.conf; then
    echo "Note: no 'plymouth' hook found in your mkinitcpio config. See README.md."
fi
