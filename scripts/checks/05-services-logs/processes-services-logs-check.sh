#!/usr/bin/env bash
set -u
SCRIPT_DIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
. "$SCRIPT_DIR/lib/ica0001-check-lib.sh"
start_report "05-protsessid-teenused-ja-logid"
load_config
check_ubuntu

for cmd in ps top systemctl journalctl systemd-analyze loginctl; do
    have "$cmd" && ok "tööriist olemas: $cmd" || warn "tööriist puudub: $cmd"
done

ok "praeguse shelli PID=$$ ja PPID=$PPID"
process_count="$(ps -e --no-headers 2>/dev/null | wc -l)"
[ "$process_count" -gt 0 ] && ok "protsesse leitud: $process_count" || fail "protsessiloendit ei saanud lugeda"

check_no_failed_units

if have systemctl; then
    enabled_count="$(systemctl list-unit-files --state=enabled --no-legend 2>/dev/null | wc -l)"
    ok "lubatud systemd üksusi: $enabled_count; arv üksi ei näita vajadust"
fi

if have journalctl; then
    err_count="$(journalctl -p err -b --no-pager 2>/dev/null | sed '/^[[:space:]]*$/d' | wc -l)"
    warn "käesoleva alglaadimise error-taseme ridu: $err_count; ava kontekst ja kontrolli tegelikku mõju"
    journalctl --disk-usage >/dev/null 2>&1 && ok "journali kettakasutuse info on loetav" || warn "journali kettakasutust ei saanud lugeda"
fi

if have systemctl; then
    timer_count="$(systemctl list-timers --all --no-legend 2>/dev/null | sed '/^[[:space:]]*$/d' | wc -l)"
    ok "systemd timereid leitud: $timer_count"
fi

# Ohutu protsessiproov muudab ainult selle skripti loodud lühiajalise protsessi
# prioriteeti ja lõpetab protsessi alati ise.
sleep 30 &
probe_pid=$!
if kill -0 "$probe_pid" 2>/dev/null; then
    ok "prooviprotsess loodi: PID=$probe_pid"
    if renice 5 -p "$probe_pid" >/dev/null 2>&1; then
        probe_nice="$(ps -o ni= -p "$probe_pid" 2>/dev/null | tr -d ' ')"
        [ "$probe_nice" = 5 ] && ok "prooviprotsessi nice-väärtus muudeti 5-ks" || warn "nice-väärtust ei saanud kinnitada"
    else
        warn "prooviprotsessi nice-väärtust ei saanud muuta"
    fi
else
    fail "prooviprotsessi ei saanud luua"
fi

# Korista prooviprotsess alati, ka siis, kui protsessiloendi lugemine või
# prioriteedi kontroll ebaõnnestus. Nii ei hoia taustaprotsess raportitoru
# avatuna ega muuda testikomplekti asjatult 30 sekundit aeglasemaks.
kill -TERM "$probe_pid" 2>/dev/null || true
wait "$probe_pid" 2>/dev/null || true
kill -0 "$probe_pid" 2>/dev/null \
    && fail "prooviprotsess jäi pärast TERM-signaali tööle" \
    || ok "prooviprotsess lõpetati TERM-signaaliga"

if [ -n "$UNIT_NAME" ]; then
    case "$UNIT_NAME" in
        *[!A-Za-z0-9_.@-]*) fail "UNIT_NAME sisaldab lubamatuid märke: $UNIT_NAME" ;;
        *)
            unit="$UNIT_NAME"; case "$unit" in *.service) ;; *) unit="$unit.service" ;; esac
            if systemctl cat "$unit" >/dev/null 2>&1; then
                ok "õppija teenuseüksus on leitav: $unit"
                systemctl is-enabled "$unit" >/dev/null 2>&1 && ok "teenuseüksus on lubatud" || warn "teenuseüksus pole lubatud"
                unit_result="$(systemctl show -p Result --value "$unit" 2>/dev/null || true)"
                [ "$unit_result" = success ] && ok "teenuseüksuse viimane tulemus on success" || warn "teenuseüksuse tulemus on '${unit_result:-tundmatu}'"
                if have systemd-analyze; then
                    unit_path="$(systemctl show -p FragmentPath --value "$unit" 2>/dev/null || true)"
                    [ -r "$unit_path" ] && systemd-analyze verify "$unit_path" >/dev/null 2>&1 \
                        && ok "teenuseüksuse fail läbib systemd-analyze verify kontrolli" \
                        || warn "teenuseüksuse faili verify-kontroll vajab tähelepanu"
                fi
                if [ -n "$LOG_MARKER" ] && journalctl -u "$unit" --no-pager 2>/dev/null | grep -Fq "$LOG_MARKER"; then
                    ok "teenuse logist leiti kokkulepitud marker"
                elif [ -n "$LOG_MARKER" ]; then
                    warn "teenuse logist ei leitud markerit '$LOG_MARKER'"
                fi
            else
                fail "õppija teenuseüksust ei leitud: $unit"
            fi
            ;;
    esac
else
    warn "õppija teenuseüksuse nime pole kontrollsätetes määratud"
fi

if [ -n "$TIMER_NAME" ]; then
    case "$TIMER_NAME" in
        *[!A-Za-z0-9_.@-]*) fail "TIMER_NAME sisaldab lubamatuid märke: $TIMER_NAME" ;;
        *)
            timer="$TIMER_NAME"; case "$timer" in *.timer) ;; *) timer="$timer.timer" ;; esac
            if systemctl cat "$timer" >/dev/null 2>&1; then
                ok "õppija taimerüksus on leitav: $timer"
                systemctl is-enabled "$timer" >/dev/null 2>&1 && ok "taimerüksus on lubatud" || warn "taimerüksus pole lubatud"
                systemctl is-active "$timer" >/dev/null 2>&1 && ok "taimerüksus on aktiivne" || warn "taimerüksus pole aktiivne"
            else
                fail "õppija taimerüksust ei leitud: $timer"
            fi
            ;;
    esac
else
    warn "õppija taimerüksuse nime pole kontrollsätetes määratud"
fi

finish_report
