#!/usr/bin/env bash
set -u
SCRIPT_DIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
. "$SCRIPT_DIR/lib/ica0001-check-lib.sh"
start_report "02-kasurida-failid-ja-abi"
load_config
check_ubuntu

for cmd in man find grep lsblk findmnt df du stat realpath; do
    have "$cmd" && ok "tööriist olemas: $cmd" || fail "vajalik tööriist puudub: $cmd"
done

if [ -d "${HOME:-/nonexistent}" ] && [ -r "$HOME" ] && [ -w "$HOME" ]; then
    ok "kodukataloog on tavakasutajale loetav ja kirjutatav"
else
    fail "kodukataloogi õigused või HOME väärtus vajavad kontrolli"
fi

for dir in /etc /var /dev /proc /run /tmp; do
    [ -d "$dir" ] && ok "FHS põhiobjekt on olemas: $dir" || warn "oodatud objekt puudub: $dir"
done

root_use="$(df -P / 2>/dev/null | awk 'NR==2{gsub(/%/,"",$5); print $5}')"
if [ -n "$root_use" ] && [ "$root_use" -lt 90 ]; then
    ok "juurfailisüsteemi täituvus on ${root_use}%"
else
    warn "juurfailisüsteem on vähemalt 90% täis või kontroll ebaõnnestus"
fi

inode_use="$(df -Pi / 2>/dev/null | awk 'NR==2{gsub(/%/,"",$5); print $5}')"
if [ -n "$inode_use" ] && [ "$inode_use" -lt 90 ]; then
    ok "juurfailisüsteemi inode'ide kasutus on ${inode_use}%"
else
    warn "inode'ide kasutus on vähemalt 90% või kontroll ebaõnnestus"
fi

if [ -n "$M2_ROOT" ]; then
    if [ ! -d "$M2_ROOT" ]; then
        fail "tööpaketi 2 harjutuspuu puudub: $M2_ROOT"
    else
        ok "tööpaketi 2 harjutuspuu on olemas: $M2_ROOT"
        file_count="$(find "$M2_ROOT" -type f 2>/dev/null | wc -l)"
        dir_count="$(find "$M2_ROOT" -mindepth 1 -type d 2>/dev/null | wc -l)"
        symlink_count="$(find "$M2_ROOT" -type l 2>/dev/null | wc -l)"
        hidden_count="$(find "$M2_ROOT" -mindepth 1 -name '.*' 2>/dev/null | wc -l)"
        [ "$file_count" -ge 3 ] && ok "harjutuspuus on vähemalt kolm faili ($file_count)" || warn "harjutuspuus on ainult $file_count faili"
        [ "$dir_count" -ge 2 ] && ok "harjutuspuus on alamkataloogid ($dir_count)" || warn "harjutuspuu ei näita veel kataloogistruktuuri"
        [ "$symlink_count" -ge 1 ] && ok "harjutuspuus on vähemalt üks sümbollink" || warn "sümbollinki ei leitud; kontrolli lingiharjutust"
        [ "$hidden_count" -ge 1 ] && ok "harjutuspuus on vähemalt üks peidetud objekt" || warn "peidetud objekti ei leitud"

        if find "$M2_ROOT" -type f -links +1 -print -quit 2>/dev/null | grep -q .; then
            ok "harjutuspuus leidub püsilinkidega fail"
        else
            warn "püsilingi näidet ei leitud; kontrolli, kas see kuulub sinu varianti"
        fi

        if find "$M2_ROOT" -type f -name '*otsing*' -size +0c -print -quit 2>/dev/null | grep -q .; then
            ok "otsingu tulemuse mittetühi tõendifail on olemas"
        else
            warn "nimega '*otsing*' mittetühja tõendifaili ei leitud"
        fi
    fi
else
    warn "tööpaketi 2 harjutuspuu M2_ROOT pole kontrollsätetes määratud"
fi

finish_report
