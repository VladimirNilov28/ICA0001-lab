#!/usr/bin/env bash
set -u
SCRIPT_DIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
. "$SCRIPT_DIR/lib/ica0001-check-lib.sh"
start_report "03-tarkvara-kasutajad-ja-oigused"
load_config
check_ubuntu

for cmd in apt dpkg id stat getent getfacl sudo visudo; do
    have "$cmd" && ok "tööriist olemas: $cmd" || warn "tööriist puudub: $cmd"
done

if have dpkg && dpkg --audit 2>/dev/null | sed '/^[[:space:]]*$/d' | grep -q .; then
    warn "dpkg audit leidis poolelioleva või vigase pakiseisu"
else
    ok "dpkg audit ei leidnud pooleliolevaid pakke"
fi

if have apt; then
    pending="$(apt list --upgradable 2>/dev/null | awk 'NR>1{n++} END{print n+0}')"
    [ "$pending" -eq 0 ] && ok "APT ei näita ootel uuendusi" || warn "$pending pakki on uuendatavad; kasuta kontrollitult käske 'sudo apt update' ja 'sudo apt full-upgrade'"
    if have apt-get; then
        removable="$(apt-get -s autoremove 2>/dev/null | awk '$1=="Remv"{n++} END{print n+0}')"
        [ "$removable" -eq 0 ] \
            && ok "APT ei näita automaatselt eemaldatavaid mittevajalikke pakke" \
            || warn "$removable pakki on simuleeritud 'sudo apt autoremove' järgi eemaldatavad"
    fi
fi

uid="$(id -u)"; gid="$(id -g)"
[ "$uid" -ge 1000 ] && ok "tavakasutaja UID: $uid" || warn "UID $uid viitab süsteemi- või erikontole"
ok "primaarne GID: $gid; rühmad: $(id -nG)"

home_perm="$(stat -c '%a' "${HOME:-/nonexistent}" 2>/dev/null || printf '?')"
case "$home_perm" in 700|750|755) ok "kodukataloogi õigused: $home_perm" ;; *) warn "kodukataloogi õigused on $home_perm; kontrolli ligipääsumaatriksit" ;; esac

if [ -r /etc/sudoers ] && have visudo; then
    visudo -cf /etc/sudoers >/dev/null 2>&1 && ok "/etc/sudoers süntaks on korras" || warn "sudoers kontroll vajab administraatori õigusi või leidis vea"
else
    warn "sudoers põhifaili ei saa tavakasutajana kontrollida; kaitsmisel näita õppejõule kontrollitud väljund"
fi

if [ -n "$PROJECT_GROUPS" ]; then
    read -r -a expected_groups <<< "$PROJECT_GROUPS"
    for group_name in "${expected_groups[@]}"; do
        if getent group "$group_name" >/dev/null 2>&1; then
            ok "projektirühm on olemas: $group_name"
        else
            fail "projektirühm puudub: $group_name"
        fi
    done
else
    warn "kontrollitavaid projektirühmi pole sätetes määratud"
fi

if [ -n "$PROJECT_USERS" ]; then
    read -r -a expected_users <<< "$PROJECT_USERS"
    for user_name in "${expected_users[@]}"; do
        if id "$user_name" >/dev/null 2>&1; then
            ok "projektikasutaja on olemas: $user_name; rühmad: $(id -nG "$user_name" 2>/dev/null)"
        else
            fail "projektikasutaja puudub: $user_name"
        fi
    done
else
    warn "kontrollitavaid projektikasutajaid pole sätetes määratud"
fi

if [ -n "$PROJECT_ROOT" ]; then
    if [ -d "$PROJECT_ROOT" ]; then
        project_mode="$(stat -c '%a' "$PROJECT_ROOT" 2>/dev/null || true)"
        project_group="$(stat -c '%G' "$PROJECT_ROOT" 2>/dev/null || true)"
        ok "ühiskataloog on olemas: $PROJECT_ROOT (rühm=$project_group, õigused=$project_mode)"
        mode_digit="${project_mode: -2:1}"
        case "$project_mode" in
            2???|3???|6???|7???) ok "ühiskataloogi SGID-bitt on määratud" ;;
            *) fail "ühiskataloogi SGID-bitt puudub: õigused=$project_mode" ;;
        esac
        case "$mode_digit" in 2|3|6|7) ok "ühiskataloog on rühmale kirjutatav" ;; *) fail "ühiskataloog pole rühmale kirjutatav" ;; esac
        wrong_group="$(find "$PROJECT_ROOT" -mindepth 1 ! -group "$project_group" -print -quit 2>/dev/null || true)"
        [ -z "$wrong_group" ] && ok "ühiskataloogi objektid pärivad oodatud rühma" || warn "leiti muu rühmaga objekt: $wrong_group"
    else
        fail "kontrollsätetes määratud ühiskataloog puudub: $PROJECT_ROOT"
    fi
else
    warn "kontrollitavat ühiskataloogi pole sätetes määratud"
fi

if [ -n "$SUDOERS_FILE" ]; then
    if [ -r "$SUDOERS_FILE" ] && have visudo; then
        visudo -cf "$SUDOERS_FILE" >/dev/null 2>&1 \
            && ok "määratud sudoers-faili süntaks on korras: $SUDOERS_FILE" \
            || fail "määratud sudoers-faili süntaks või ligipääs on vigane: $SUDOERS_FILE"
        if grep -Eq 'NOPASSWD:[[:space:]]*ALL([[:space:]]|$)' "$SUDOERS_FILE"; then
            fail "sudoers-fail sisaldab liiga laia NOPASSWD: ALL õigust"
        else
            ok "sudoers-failis ei leitud NOPASSWD: ALL üldõigust"
        fi
    else
        fail "määratud sudoers-fail puudub, pole loetav või visudo puudub: $SUDOERS_FILE"
    fi
else
    warn "tööpaketi sudoers-faili pole kontrollsätetes määratud"
fi

finish_report
