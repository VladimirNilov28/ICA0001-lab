#!/usr/bin/env bash

# Ühine teek ICA0001 hetkeseisupõhistele kontrollidele.
# Teek ei säilita edenemist ega muuda kontrollitavat süsteemi.

set -u

PASS=0
WARN=0
FAIL=0
TEE_PID=""
CONFIG_FILE=""

# Mittesalajased, õppija enda laborile vastavad kontrollsätted. Tühjad
# väärtused tähendavad, et vastav tingimus tuleb kontrollida käsitsi.
ROLE=""
WORKSTATION_HOST=""
SERVER_HOST=""
SERVER_LAB_IP=""
LAB_CIDR=""
SSH_USER=""
SSH_PUBLIC_KEY=""
SSH_PORT="22"
M2_ROOT=""
PROJECT_GROUPS=""
PROJECT_USERS=""
PROJECT_ROOT=""
SUDOERS_FILE=""
UNIT_NAME=""
TIMER_NAME=""
LOG_MARKER=""
STUDENT_SCRIPT=""
BACKUP_SOURCE=""
BACKUP_TARGET=""
RESTORE_TARGET=""

ok()   { printf 'PASS  %s\n' "$*"; PASS=$((PASS + 1)); }
warn() { printf 'WARN  %s\n' "$*"; WARN=$((WARN + 1)); }
fail() { printf 'FAIL  %s\n' "$*"; FAIL=$((FAIL + 1)); }
have() { command -v "$1" >/dev/null 2>&1; }

# Use scoped sudo only when the remote runner explicitly supplied a temporary
# password file. The check itself stays under the ordinary user's identity.
run_privileged() {
    if [ "$(id -u)" -eq 0 ]; then
        "$@"
        return
    fi
    local password_file="${ICA0001_SUDO_PASSWORD_FILE:-}"
    if [ -n "$password_file" ] && [ -r "$password_file" ]; then
        sudo -S -p '' -- "$@" < "$password_file"
    else
        "$@"
    fi
}

trim_value() {
    local value="$1"
    value="${value#"${value%%[![:space:]]*}"}"
    value="${value%"${value##*[![:space:]]}"}"
    case "$value" in
        \"*\") value="${value#\"}"; value="${value%\"}" ;;
        \'*\') value="${value#\'}"; value="${value%\'}" ;;
    esac
    printf '%s' "$value"
}

load_config() {
    local default_root="${XDG_CONFIG_HOME:-${HOME:?HOME puudub}/.config}"
    CONFIG_FILE="${ICA0001_CONFIG:-$default_root/ica0001/kontrollsatted.conf}"
    if [ ! -r "$CONFIG_FILE" ]; then
        warn "täpsete järeltingimuste sätted puuduvad: $CONFIG_FILE; jätkan üldkontrolliga"
        return 0
    fi

    local raw key value line=0
    while IFS= read -r raw || [ -n "$raw" ]; do
        line=$((line + 1))
        case "$raw" in ''|'#'*) continue ;; esac
        case "$raw" in
            *=*) key="${raw%%=*}"; value="${raw#*=}" ;;
            *) warn "sättefaili rida $line jäeti vahele: puudub ="; continue ;;
        esac
        key="$(trim_value "$key")"
        value="$(trim_value "$value")"
        case "$key" in
            ROLE|WORKSTATION_HOST|SERVER_HOST|SERVER_LAB_IP|LAB_CIDR|SSH_USER|SSH_PUBLIC_KEY|SSH_PORT|M2_ROOT|PROJECT_GROUPS|PROJECT_USERS|PROJECT_ROOT|SUDOERS_FILE|UNIT_NAME|TIMER_NAME|LOG_MARKER|STUDENT_SCRIPT|BACKUP_SOURCE|BACKUP_TARGET|RESTORE_TARGET)
                printf -v "$key" '%s' "$value"
                ;;
            *) warn "tundmatu sättevõti real $line: $key" ;;
        esac
    done < "$CONFIG_FILE"
    ok "kontrollsätted loeti failist $CONFIG_FILE"
}

check_named_evidence() {
    local label="$1" path="$2"
    if [ -n "$path" ] && [ -s "$path" ]; then
        ok "$label: $path"
    elif [ -n "$path" ]; then
        fail "$label puudub või on tühi: $path"
    else
        warn "$label tee pole kontrollsätetes määratud"
    fi
}

start_report() {
    local part="$1"
    local state_root="${XDG_STATE_HOME:-${HOME:?HOME puudub}/.local/state}"
    local report_dir="${ICA0001_REPORT_DIR:-$state_root/ica0001/reports}"
    mkdir -p -- "$report_dir" || {
        printf 'Raportikausta loomine ebaõnnestus: %s\n' "$report_dir" >&2
        exit 2
    }
    REPORT_FILE="$report_dir/${part}-latest.txt"
    export REPORT_FILE
    exec 3>&1 4>&2
    exec > >(tee "$REPORT_FILE") 2>&1
    TEE_PID="$!"
    printf 'ICA0001 %s enesekontroll\n' "$part"
    printf 'Aeg: %s\n' "$(date --iso-8601=seconds 2>/dev/null || date)"
    printf 'Masin: %s | kasutaja: %s\n' "$(hostname 2>/dev/null || printf '?')" "$(id -un 2>/dev/null || printf '?')"
    printf 'Raport: %s\n\n' "$REPORT_FILE"
    if [ "$(id -u)" -eq 0 ]; then
        warn "Skript käivitati root-kasutajana; õppija tõend tuleb üldjuhul koguda tavakasutajana"
    fi
}

check_ubuntu() {
    if [ ! -r /etc/os-release ]; then
        fail "/etc/os-release ei ole loetav"
        return
    fi
    # shellcheck disable=SC1091
    . /etc/os-release
    if [ "${ID:-}" = "ubuntu" ]; then
        ok "Ubuntu alus: ${PRETTY_NAME:-$ID}"
    else
        warn "Aine põhikeskkond on Ubuntu; leitud ${PRETTY_NAME:-tundmatu Linux}"
    fi
}

check_boot_persistence() {
    if [ -r /proc/sys/kernel/random/boot_id ]; then
        ok "Alglaadimise identifikaator on loetav: $(cut -c1-8 /proc/sys/kernel/random/boot_id)…"
    else
        warn "Alglaadimise identifikaatorit ei saanud lugeda"
    fi
    if have uptime; then
        ok "Süsteemi tööaeg: $(uptime -p 2>/dev/null || uptime)"
    fi
}

check_no_failed_units() {
    if ! have systemctl; then
        warn "systemctl puudub või keskkond ei kasuta systemd-d"
        return
    fi
    local count
    count="$(systemctl --failed --no-legend 2>/dev/null | sed '/^[[:space:]]*$/d' | wc -l)"
    if [ "$count" -eq 0 ]; then
        ok "systemd failed-olekus üksusi ei ole"
    else
        warn "$count systemd üksust on failed-olekus; vaata käsku 'systemctl --failed' ja logi"
    fi
}

finish_report() {
    local status=0
    printf '\nKokku: PASS=%d WARN=%d FAIL=%d\n' "$PASS" "$WARN" "$FAIL"
    printf 'WARN vajab põhjendust; PASS ei tõenda üksi õpiväljundi saavutamist ega anna hinnet.\n'
    printf 'Ava raport: %s\n' "$REPORT_FILE"
    # Väljumiskood 0: tehnilist FAIL-tulemust ei leitud; 1: vähemalt üks FAIL.
    # WARN ei muuda väljumiskoodi, sest selle sobivuse peab otsustama inimene.
    [ "$FAIL" -eq 0 ] || status=1

    # Sulge tee kirjutusots, oota `tee` lõpuni ja tagasta alles siis.  Vastasel
    # korral võib järgmine protsess näha veel poolikut raportit.
    exec 1>&3 2>&4
    exec 3>&- 4>&-
    if ! wait "$TEE_PID"; then
        status=2
    fi
    return "$status"
}
