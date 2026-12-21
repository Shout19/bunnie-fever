#!/usr/bin/env bash
# Starts the theme in the real GRUB, but inside a virtual machine (QEMU).
# Nothing on your computer changes, the entries do nothing.
#   ./preview.sh                       window to try it out (arrow keys)
#   ./preview.sh --shot FILE.png [N]   screenshot, presses "down" N times before
set -eu
HERE=$(dirname "$(readlink -f "$0")")
cd "$HERE/build" 2>/dev/null && [ -s theme.txt ] || { echo "Run ./build.py first" >&2; exit 1; }
if [ "${1:-}" = --shot ]; then shot=$(cd "$OLDPWD" && realpath -m "${2:?file name missing}"); fi
size=$(sed -n '1s/.* at \([0-9]*x[0-9]*\).*/\1/p' theme.txt); w=${size%x*}; h=${size#*x}
mk=$(command -v grub-mkstandalone || command -v grub2-mkstandalone) || { echo "grub-mkstandalone is missing" >&2; exit 1; }
for d in /usr/share/edk2/x64 /usr/share/OVMF /usr/share/edk2/ovmf /usr/share/ovmf/x64; do
    for s in .4m _4M ""; do
        [ -f "$d/OVMF_CODE$s.fd" ] && [ -f "$d/OVMF_VARS$s.fd" ] && { code="$d/OVMF_CODE$s.fd"; vars="$d/OVMF_VARS$s.fd"; break 2; }
    done
done
[ -n "${code:-}" ] || { echo "UEFI firmware for QEMU is missing (package edk2-ovmf)" >&2; exit 1; }
T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT
mkdir -p "$T/esp/EFI/BOOT"
cat > "$T/grub.cfg" <<CFG
insmod all_video
insmod gfxterm
insmod gfxmenu
insmod png
insmod jpeg
loadfont (memdisk)/unicode.pf2
loadfont (memdisk)/theme/big.pf2
loadfont (memdisk)/theme/small.pf2
set gfxmode=$size,auto
terminal_output gfxterm
set theme=(memdisk)/theme/theme.txt
export theme
set timeout=${TIMEOUT:-10}
menuentry 'Arch Linux' --class arch --class gnu-linux { true; }
submenu 'Advanced options' --class advanced {
  menuentry 'Linux' --class gnu-linux { true; }
  menuentry 'Linux LTS' --class gnu-linux { true; }
}
menuentry 'UEFI settings' --class uefi { true; }
menuentry 'Windows' --class windows { true; }
CFG
files=(); while IFS= read -r f; do files+=("theme/${f#./}=$f"); done < <(find . -type f ! -name '*.log')
for f in /usr/share/grub/unicode.pf2 /usr/share/grub2/unicode.pf2 /boot/grub/fonts/unicode.pf2; do      # for console and editor
    [ -r "$f" ] && { files+=("unicode.pf2=$f"); break; }
done
"$mk" -O x86_64-efi -o "$T/esp/EFI/BOOT/BOOTX64.EFI" --locales= --fonts= --themes= "boot/grub/grub.cfg=$T/grub.cfg" "${files[@]}" >/dev/null
cp "$vars" "$T/vars.fd"; chmod u+w "$T/vars.fd"
QEMU=(qemu-system-x86_64 -m 512 -net none -vga none -device "VGA,edid=on,xres=$w,yres=$h,vgamem_mb=64"
    -drive "if=pflash,format=raw,readonly=on,file=$code" -drive "if=pflash,format=raw,file=$T/vars.fd" -drive "format=raw,file=fat:rw:$T/esp")
[ -w /dev/kvm ] && QEMU+=(-enable-kvm -cpu host)
if [ -n "${shot:-}" ]; then
    command -v socat >/dev/null || { echo "socat is missing" >&2; exit 1; }
    "${QEMU[@]}" -display none -monitor "unix:$T/mon,server,nowait" & q=$!
    sleep "${WAIT:-9}"
    say() { printf '%s\n' "$1" | socat - "UNIX-CONNECT:$T/mon" >/dev/null; sleep .4; }
    for ((i = 0; i < ${3:-0}; i++)); do say "sendkey down"; done
    [ -z "${ENTER:-}" ] || { say "sendkey ret"; sleep 3; }
    say "screendump $T/shot.ppm"; sleep 1; kill $q; wait $q 2>/dev/null || true
    rm -f "$shot"; magick "$T/shot.ppm" "$shot" && echo "$shot"
else
    "${QEMU[@]}" -display gtk,zoom-to-fit=on -name "bunnie-fever GRUB preview"
fi
