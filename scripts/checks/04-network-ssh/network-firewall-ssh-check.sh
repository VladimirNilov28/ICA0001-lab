#!/usr/bin/env bash
set -u
SCRIPT_DIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
. "$SCRIPT_DIR/lib/ica0001-check-lib.sh"
start_report "04-vork-tulemüür-ja-ssh"
load_config
check_ubuntu

for cmd in ip ss ssh ssh-keygen; do
    have "$cmd" && ok "tööriist olemas: $cmd" || fail "vajalik tööriist puudub: $cmd"
done

ssh_client_version="$(ssh -V 2>&1 || true)"
[ -n "$ssh_client_version" ] \
    && ok "OpenSSH kliendi versioonitunnus: $ssh_client_version" \
    || warn "OpenSSH kliendi versioonitunnust ei saanud lugeda"

if have dpkg-query; then
    openssh_packages="$(dpkg-query -W -f='${binary:Package}=${Version}\n' openssh-client openssh-server 2>/dev/null || true)"
    [ -n "$openssh_packages" ] \
        && ok "paigaldatud OpenSSH paketid: $(printf '%s' "$openssh_packages" | tr '\n' ' ')" \
        || warn "OpenSSH pakettide täisversioone ei saanud dpkg andmebaasist lugeda"
else
    warn "dpkg-query puudub; OpenSSH paketi täisversiooni ei kontrollitud"
fi

if have apt-cache; then
    openssh_candidate="$(apt-cache policy openssh-client openssh-server 2>/dev/null \
        | awk '/^[^ ]/{pkg=$1} /Candidate:/{print pkg $2}' | tr '\n' ' ')"
    [ -n "$openssh_candidate" ] \
        && ok "OpenSSH pakiallika kandidaatversioonid: $openssh_candidate" \
        || warn "OpenSSH kandidaatversioone ei saanud pakiallikast lugeda"
else
    warn "apt-cache puudub; OpenSSH pakiallika kandidaatversiooni ei kontrollitud"
fi

if have ip; then
    ip -br link 2>/dev/null | awk '$1!="lo"{n++} END{exit n==0}' && ok "loopback-väline võrguliides on olemas" || fail "võrguliidest ei leitud"
    ip route 2>/dev/null | awk '$1=="default"{found=1} END{exit !found}' && ok "vaikemarsruut on olemas" || warn "vaikemarsruuti pole; isoleeritud laboris võib see olla teadlik"
fi

if [ -d /etc/netplan ]; then
    yaml_count="$(find /etc/netplan -maxdepth 1 -type f \( -name '*.yaml' -o -name '*.yml' \) 2>/dev/null | wc -l)"
    [ "$yaml_count" -gt 0 ] && ok "Netplani seadistusfaile: $yaml_count" || warn "Netplani YAML faili ei leitud"
else
    warn "/etc/netplan puudub"
fi

if have ufw; then
    state="$(run_privileged ufw status 2>/dev/null | awk -F': ' '/^Status:/{print $2; exit}')"
    [ "$state" = active ] && ok "UFW on aktiivne" || warn "UFW pole aktiivne või olek pole loetav"
else
    warn "UFW puudub"
fi

if have sshd; then
    run_privileged sshd -t 2>/dev/null && ok "sshd konfiguratsiooni süntaks on korras" || warn "sshd -t vajab õigusi või leidis vea"
else
    warn "sshd puudub; tööjaamas võib see olla teadlik"
fi

listeners="$(ss -lnt 2>/dev/null | awk 'NR>1{n++} END{print n+0}')"
ok "TCP kuulavaid pesasid: $listeners; iga kuulaja vajab põhjendust"

if [ -n "$SERVER_LAB_IP" ]; then
    case "$SERVER_LAB_IP" in
        *[!0-9A-Fa-f:.]*) fail "SERVER_LAB_IP sisaldab lubamatuid märke: $SERVER_LAB_IP" ;;
        *)
            ip route get "$SERVER_LAB_IP" >/dev/null 2>&1 \
                && ok "marsruut serverini $SERVER_LAB_IP on olemas" \
                || fail "marsruuti serverini $SERVER_LAB_IP ei leitud"
            ;;
    esac
else
    warn "serveri laboriaadress pole kontrollsätetes määratud"
fi

case "$SSH_PORT" in
    ''|*[!0-9]*) fail "SSH_PORT peab olema arv, leitud '$SSH_PORT'" ;;
    *)
        if [ "$SSH_PORT" -ge 1 ] && [ "$SSH_PORT" -le 65535 ]; then
            ok "SSH port on arvulises vahemikus: $SSH_PORT"
        else
            fail "SSH port on lubatud vahemikust väljas: $SSH_PORT"
        fi
        ;;
esac

if [ -n "$SSH_PUBLIC_KEY" ]; then
    if [ -r "$SSH_PUBLIC_KEY" ] && ssh-keygen -lf "$SSH_PUBLIC_KEY" >/dev/null 2>&1; then
        ok "SSH avalik võti ja sõrmejälg on loetavad: $(ssh-keygen -lf "$SSH_PUBLIC_KEY" | awk '{print $2, $4}')"
    else
        fail "määratud SSH avalik võti puudub või on vigane: $SSH_PUBLIC_KEY"
    fi
else
    warn "SSH avaliku võtme faili pole kontrollsätetes määratud"
fi

if [ "$ROLE" = server ]; then
    printf 'INFO  Client-to-Server key access is probed from the workstation; server self-login is not tested\n'
elif [ -n "$SERVER_LAB_IP" ] && [ -n "$SSH_USER" ] && [[ "$SSH_PORT" =~ ^[0-9]+$ ]]; then
    if have timeout; then
        ssh_identity_args=()
        if { [ "$ROLE" = client ] || [ "$ROLE" = workstation ]; } && [[ "$SSH_PUBLIC_KEY" == *.pub ]]; then
            identity_file="${SSH_PUBLIC_KEY%.pub}"
            if [ -r "$identity_file" ]; then
                ssh_identity_args=(-i "$identity_file" -o IdentitiesOnly=yes)
            fi
        fi
        if timeout 5 ssh "${ssh_identity_args[@]}" -o BatchMode=yes -o ConnectTimeout=4 -o StrictHostKeyChecking=yes \
            -p "$SSH_PORT" "$SSH_USER@$SERVER_LAB_IP" true >/dev/null 2>&1; then
            ok "võtmepõhine SSH proov tavakasutajana õnnestus: $SSH_USER@$SERVER_LAB_IP:$SSH_PORT"
        else
            warn "võtmepõhine SSH proov ei õnnestunud; kontrolli known_hosts, kasutajat, võtit ja tulemüüri"
        fi
    else
        warn "timeout puudub; automaatset SSH proovi ei tehtud"
    fi
else
    warn "SSH ühendusprooviks puudub serveri aadress või tavakasutaja"
fi

if [ "$ROLE" = server ] && have sshd; then
    effective_sshd="$(run_privileged sshd -T 2>/dev/null || true)"
    if [ -n "$effective_sshd" ]; then
        printf '%s\n' "$effective_sshd" | grep -Eq '^passwordauthentication no$' \
            && ok "sshd tõhus seadistus keelab salasõnaga autentimise" \
            || warn "sshd tõhus seadistus ei näita 'PasswordAuthentication no'"
        printf '%s\n' "$effective_sshd" | grep -Eq '^permitrootlogin (no|prohibit-password|forced-commands-only)$' \
            && ok "sshd tõhus seadistus piirab root-kasutaja sisselogimist" \
            || fail "sshd tõhus seadistus lubab või ei tõenda root-kasutaja piiramist"
        if printf '%s\n' "$effective_sshd" | grep -Eq '^allowagentforwarding no$'; then
            ok "sshd tõhus seadistus keelab agendi edastamise"
        elif printf '%s\n' "$effective_sshd" | grep -Eq '^allowagentforwarding yes$'; then
            warn "sshd lubab agendi edastamist; ära kasuta ssh -A või ForwardAgent yes ilma põhjendatud vajaduse ja usaldusmudelita"
        else
            warn "sshd agendi edastamise tõhusat sätet ei leitud"
        fi
    else
        warn "sshd tõhusat seadistust ei saanud lugeda"
    fi
fi

if have ufw && [ -n "$LAB_CIDR" ] && [[ "$SSH_PORT" =~ ^[0-9]+$ ]]; then
    ufw_rules="$(run_privileged ufw status 2>/dev/null || true)"
    if printf '%s\n' "$ufw_rules" | grep -F "$LAB_CIDR" | grep -Eq "(^|[^0-9])${SSH_PORT}(/tcp)?([^0-9]|$)"; then
        ok "UFW reeglistikus leidub laborivõrgule $LAB_CIDR SSH-port $SSH_PORT"
    else
        warn "UFW väljund ei tõenda laborivõrgule $LAB_CIDR piiratud SSH-porti $SSH_PORT"
    fi
fi
finish_report
