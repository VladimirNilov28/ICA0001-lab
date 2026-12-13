#!/usr/bin/env bash
set -u
SCRIPT_DIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
# shellcheck source=lib/ica0001-check-lib.sh
. "$SCRIPT_DIR/lib/ica0001-check-lib.sh"
start_report "01-labor-paigaldus-ja-algseis"
load_config
check_ubuntu
check_boot_persistence

current_host="$(hostnamectl --static 2>/dev/null || hostname 2>/dev/null || true)"
if [ -n "$current_host" ]; then
    ok "masinanimi on määratud: $current_host"
else
    warn "masinanime ei saanud kontrollida"
fi

expected_host=""
case "$ROLE" in
    workstation) expected_host="$WORKSTATION_HOST" ;;
    server) expected_host="$SERVER_HOST" ;;
    "") warn "masina roll (workstation/server) pole kontrollsätetes määratud" ;;
    *) warn "tundmatu masina roll kontrollsätetes: $ROLE" ;;
esac
if [ -n "$expected_host" ]; then
    [ "$current_host" = "$expected_host" ] \
        && ok "masinanimi vastab rollile '$ROLE': $expected_host" \
        || fail "masinanimi '$current_host' ei vasta rolli '$ROLE' oodatud nimele '$expected_host'"
elif [ -n "$ROLE" ]; then
    warn "roll on määratud, kuid selle oodatud masinanimi puudub kontrollsätetest"
fi

have findmnt && findmnt -no SOURCE,FSTYPE,TARGET / >/dev/null 2>&1 && ok "juurfailisüsteem: $(findmnt -no SOURCE,FSTYPE,TARGET /)" || fail "juurfailisüsteemi ei saanud kontrollida"
have lsblk && ok "plokkseadmete olek on loetav" || fail "lsblk puudub"

if have ip; then
    ip -br link 2>/dev/null | awk '$1!="lo" && $2=="UP"{found=1} END{exit !found}' && ok "vähemalt üks loopback-väline liides on UP" || warn "loopback-välist UP-liidest ei leitud"
    ip -br address 2>/dev/null | awk '$3 ~ /[0-9]+\./ || $3 ~ /:/{found=1} END{exit !found}' && ok "vähemalt üks IP-aadress on olemas" || warn "IP-aadressi ei leitud"
else
    fail "ip käsk puudub"
fi

if [ -d "${HOME:-/nonexistent}/.ssh" ]; then
    perms="$(stat -c '%a' "$HOME/.ssh" 2>/dev/null || printf '?')"
    case "$perms" in 700) ok "~/.ssh õigused on 700" ;; *) warn "~/.ssh õigused on $perms; põhjenda ja kontrolli vähimaid õigusi" ;; esac
else
    warn "~/.ssh kataloogi pole veel loodud"
fi

if [ -n "$SSH_PUBLIC_KEY" ]; then
    if [ -r "$SSH_PUBLIC_KEY" ] && grep -Eq '^(ssh-ed25519|sk-ssh-ed25519@openssh.com)[[:space:]]' "$SSH_PUBLIC_KEY"; then
        ok "Ed25519 avalik võti on loetav: $SSH_PUBLIC_KEY"
        have ssh-keygen && ok "võtme sõrmejälg: $(ssh-keygen -lf "$SSH_PUBLIC_KEY" 2>/dev/null | awk '{print $2, $4}')"
    elif [ -r "$SSH_PUBLIC_KEY" ]; then
        fail "avalik võti ei ole nõutud Ed25519 kujul: $SSH_PUBLIC_KEY"
    else
        fail "kontrollsätetes määratud avalik võti puudub: $SSH_PUBLIC_KEY"
    fi
else
    warn "Ed25519 avaliku võtme faili pole kontrollsätetes määratud"
fi

if [ "$ROLE" = server ]; then
    if have dpkg && dpkg-query -W -f='${Status}' openssh-server 2>/dev/null | grep -q 'install ok installed'; then
        ok "serveri rollis on openssh-server paigaldatud"
    else
        fail "serveri rollis ei leitud paigaldatud openssh-server pakki"
    fi
fi

if [ -n "$EVIDENCE_ROOT" ]; then
    if [ -d "$EVIDENCE_ROOT" ]; then
        evidence_count="$(find "$EVIDENCE_ROOT" -maxdepth 2 -type f -size +0c 2>/dev/null | wc -l)"
        [ "$evidence_count" -gt 0 ] \
            && ok "tõendikaustas on $evidence_count mittetühja faili" \
            || warn "tõendikaust on olemas, kuid mittetühje tõendifaile ei leitud: $EVIDENCE_ROOT"
    else
        fail "kontrollsätetes määratud tõendikaust puudub: $EVIDENCE_ROOT"
    fi
else
    warn "tõendikausta pole kontrollsätetes määratud"
fi

check_no_failed_units
finish_report
