#!/bin/sh
# Rackside OS installer, run as root on the GL.iNet Comet Pro (RM10) with GL.iNet's own firmware, over SSH:
#   ssh -t root@<device address> 'curl -fsSLo /tmp/install.sh https://rackside-kvm.github.io/install.sh && sh /tmp/install.sh'
# It downloads the newest Rackside OS release that carries a system image, checks the release's signature
# with the project key below and every file's SHA-256, then:
#   1. puts the system image on the userdata partition, where Rackside OS boots it from (/userdata/system/os),
#      and, if the owner chooses to erase GL.iNet's settings, leaves a marker for Rackside OS to do it at its
#      first start (/userdata/system/erase-stock-settings);
#   2. writes Rackside OS's boot image to the boot partition, last, and checks it by reading it back;
#   3. restarts into Rackside OS.
# Nothing else is written: not U-Boot, not its recovery mode, not the loader or the partition table, and
# not the partition GL.iNet's system runs from. GL.iNet's recovery (hold reset while powering on) can
# always put GL.iNet's firmware back. Generated from scripts/installer/install-from-stock.sh.in.
set -eu

REPO="Rackside-KVM/Rackside-RM10"            # owner/name on GitHub
FILE="rackside-os-rm10"            # release file names start with this
API="https://api.github.com/repos/$REPO/releases?per_page=30"
WORK=/userdata/system/os
ERASE_MARK=/userdata/system/erase-stock-settings
BOOT_DEV=/dev/mmcblk0p3
DATA_DEV=/dev/mmcblk0p8

say() { printf '%s\n' "$*"; }
CHANGED="Nothing on the device was changed."
die() { printf 'Stopped: %s\n%s\n' "$*" "$CHANGED" >&2; exit 1; }
partname() { sed -n 's/^PARTNAME=//p' "/sys/class/block/$1/uevent" 2>/dev/null; }

# Is this the right device, on GL.iNet's firmware, with the layout this installer knows?
[ "$(id -u)" = 0 ] || die "run it as root"
# GL.iNet's firmware for this model says so in /etc/version (RK_MODEL=RM10); the device tree only names
# Rockchip's board.
grep -q "^RK_MODEL=RM10$" /etc/version 2>/dev/null && grep -qa "rockchip,rv1126b" /proc/device-tree/compatible \
	|| die "this is not a GL.iNet Comet Pro (RM10) on GL.iNet's firmware"
[ ! -x /usr/libexec/rm10/os-slot ] \
	|| die "Rackside OS is already running here: update it from its System page or front screen instead"
[ "$(partname mmcblk0p3)" = boot ] && [ "$(partname mmcblk0p8)" = userdata ] \
	|| die "the partitions are not the ones this installer knows (boot on p3, userdata on p8)"
grep -q "^$DATA_DEV /userdata ext4 " /proc/mounts || die "the userdata partition is not mounted on /userdata"
for tool in curl openssl python3 sha256sum dd; do
	command -v "$tool" > /dev/null || die "this firmware has no $tool"
done

TMP=$(mktemp -d /tmp/install.XXXXXX)
trap 'rm -rf "$TMP"' EXIT
cat > "$TMP/key.pem" <<'KEY'
-----BEGIN PUBLIC KEY-----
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
QIW/KohT
-----END PUBLIC KEY-----
KEY

say "Looking for the newest Rackside OS release on GitHub..."
curl -fsSL --retry 3 -H "Accept: application/vnd.github+json" "$API" -o "$TMP/releases.json" \
	|| die "could not reach GitHub (is the device online?)"
# The newest release that is not a draft or a pre-release and carries the signed manifest, the system
# image and the boot image. Prints: tag, then one "name url" line per file.
python3 - "$TMP/releases.json" "$FILE" > "$TMP/pick" <<'PY' || die "no release with an image yet"
import json, sys
rels, prefix = json.load(open(sys.argv[1])), sys.argv[2]
for rel in rels:
    if rel.get("draft") or rel.get("prerelease"):
        continue
    assets = {a["name"]: a["browser_download_url"] for a in rel.get("assets", [])}
    ver = rel.get("tag_name", "").lstrip("v")
    want = ["manifest.json", "manifest.json.sig", f"{prefix}-{ver}.squashfs", f"{prefix}-{ver}-boot.img"]
    if all(n in assets for n in want):
        print(rel["tag_name"])
        for n in want:
            print(n, assets[n])
        sys.exit(0)
sys.exit(1)
PY
TAG=$(sed -n 1p "$TMP/pick")
VER=${TAG#v}
IMAGE="$FILE-$VER.squashfs"
BOOT="$FILE-$VER-boot.img"
say "Found $TAG."

fetch() { # name, destination
	url=$(awk -v n="$1" '$1 == n { print $2 }' "$TMP/pick")
	curl -fL --retry 3 --progress-bar "$url" -o "$2" || die "the download of $1 failed"
}
fetch manifest.json "$TMP/manifest.json"
fetch manifest.json.sig "$TMP/manifest.json.sig"
openssl pkeyutl -verify -pubin -inkey "$TMP/key.pem" -rawin -in "$TMP/manifest.json" \
	-sigfile "$TMP/manifest.json.sig" > /dev/null 2>&1 \
	|| die "the release's signature does not match the project key"
# What the signed manifest says each file is: name, size, SHA-256.
python3 - "$TMP/manifest.json" "$IMAGE" "$BOOT" > "$TMP/expect" <<'PY' || die "the signed manifest does not describe this release's files"
import json, sys
m, image, boot = json.load(open(sys.argv[1])), sys.argv[2], sys.argv[3]
b = m.get("boot") or {}
assert m.get("image") == image and b.get("file") == boot
print(m["size"], m["sha256"])
print(b["size"], b["sha256"])
PY
check() { # file, line of $TMP/expect
	set -- "$1" $(sed -n "$2p" "$TMP/expect")
	[ "$(wc -c < "$1" | tr -d ' ')" = "$2" ] && [ "$(sha256sum "$1" | cut -d' ' -f1)" = "$3" ]
}

boot_size=$(sed -n '2s/ .*//p' "$TMP/expect")
part_bytes=$(( $(cat /sys/class/block/mmcblk0p3/size) * 512 ))
[ "$boot_size" -le "$part_bytes" ] || die "the boot image does not fit the boot partition"
free_kb=$(df -kP /userdata | awk 'NR == 2 { print $4 }')
need_kb=$(( $(sed -n '1s/ .*//p' "$TMP/expect") / 1024 + 4096 ))
[ "$free_kb" -gt "$need_kb" ] || die "/userdata needs $need_kb KB free and has $free_kb"

say ""
say "This installs Rackside OS $VER (signature checked) on this device:"
say "  - the system image goes to /userdata/system/os (next you choose whether GL.iNet's settings stay);"
say "  - the boot partition gets Rackside OS's boot image; GL.iNet's system will no longer start;"
say "  - U-Boot and its recovery mode are not touched: holding reset while powering on still"
say "    reaches GL.iNet's recovery, which can put GL.iNet's firmware back."
say "Afterwards the device restarts. Its front screen shows the code for the new web password."
say "Do not unplug it while this runs."
printf 'Type yes to install: '
read -r answer < /dev/tty || answer=""
[ "$answer" = yes ] || die "not confirmed"

# GL.iNet's system is running from these settings now, so Rackside OS erases them, at its first start.
say ""
say "GL.iNet's settings are on this device: passwords, Wi-Fi networks, SSH keys, the link to GL.iNet's"
say "cloud, and its logs in /userdata/log. Rackside OS does not use them."
say "  keep:  they stay, and come back if you return to GL.iNet's firmware, unless its"
say "         firmware file erases the data partition (not tested yet);"
say "  erase: Rackside OS deletes them at its first start. This cannot be undone."
while :; do
	printf 'Type keep or erase: '
	read -r stock < /dev/tty || die "not confirmed"
	case "$stock" in keep | erase) break ;; esac
done

CHANGED="Only this installer's files in /userdata/system may be left; GL.iNet's system does not use them."
# "keep" takes back an "erase" of an earlier run, before anything else can fail.
if [ "$stock" = keep ]; then
	rm -f "$ERASE_MARK" || die "could not remove $ERASE_MARK"
	sync
fi
mkdir -p "$WORK"
fetch "$IMAGE" "$WORK/a.squashfs.new"
check "$WORK/a.squashfs.new" 1 || { rm -f "$WORK/a.squashfs.new"; die "the system image does not match the signed manifest"; }
fetch "$BOOT" "$TMP/boot.img"
check "$TMP/boot.img" 2 || { rm -f "$WORK/a.squashfs.new"; die "the boot image does not match the signed manifest"; }

# The system image in slot a, confirmed: Rackside OS's first start boots it. Each file is written beside and
# renamed, so a power cut leaves the old one or the new one.
mv "$WORK/a.squashfs.new" "$WORK/a.squashfs"
# A system installed before keeps kernel copies and trial marks here (/init): none of them belong to this one.
rm -f "$WORK/b.squashfs" "$WORK"/boot-*
printf 'active=a\n' > "$WORK/state.new"
sync
mv "$WORK/state.new" "$WORK/state"
sync
# "erase", on the disk before the boot partition changes. From here on a failure leaves it asked for.
PENDING=
if [ "$stock" = erase ]; then
	true > "$ERASE_MARK" || die "could not write $ERASE_MARK"
	PENDING="
The erase you asked for stays pending: the next start of Rackside OS erases GL.iNet's settings, also if
Rackside OS is installed another way, unless you answer keep when you run the installer again."
fi
sync

CHANGED="GL.iNet's system no longer starts. Run the installer again, or put GL.iNet's firmware back
through its recovery (hold reset while powering on).$PENDING"
say "Writing the boot partition..."
dd if="$TMP/boot.img" of="$BOOT_DEV" bs=1M conv=fsync 2> /dev/null || die "writing the boot partition failed"
sync
echo 3 > /proc/sys/vm/drop_caches
[ "$(head -c "$boot_size" "$BOOT_DEV" | sha256sum | cut -d' ' -f1)" = "$(sed -n '2s/.* //p' "$TMP/expect")" ] \
	|| die "the boot partition does not read back as written: run the installer again before restarting"
say "Done. Restarting into Rackside OS $VER."
sleep 2
reboot
