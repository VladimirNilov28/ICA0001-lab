#!/usr/bin/env bash
set -u
SCRIPT_DIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
. "$SCRIPT_DIR/lib/ica0001-check-lib.sh"
start_report "06-skript-varundus-ja-tervikdiagnostika"
load_config
check_ubuntu
check_boot_persistence
check_no_failed_units

for cmd in bash sha256sum tar rsync stat findmnt; do
    have "$cmd" && ok "tööriist olemas: $cmd" || warn "tööriist puudub: $cmd"
done

if [ -n "${1:-}" ]; then
    TARGET="$1"
elif [ -n "$RESTORE_TARGET" ]; then
    TARGET="$RESTORE_TARGET"
else
    TARGET=""
fi

if [ -n "$TARGET" ]; then
    if [ -e "$TARGET" ]; then
        ok "kontrollitav varukoopia või taastatud objekt on olemas: $TARGET"
        if [ -f "$TARGET" ]; then
            ok "SHA256: $(sha256sum -- "$TARGET" | awk '{print $1}')"
        else
            file_count="$(find "$TARGET" -type f 2>/dev/null | wc -l)"
            ok "kontrollitavas kataloogis on $file_count faili"
        fi
    else
        fail "argumendina antud varukoopia/taastatud objekt puudub: $TARGET"
    fi
else
    warn "varukoopia või taastatud objekti teed ei antud argumendi ega RESTORE_TARGET sättega"
fi

state_root="${XDG_STATE_HOME:-${HOME:?HOME puudub}/.local/state}"
case "$REPORT_FILE" in "$state_root"/*) ok "raport asub püsivas kasutaja olekukaustas" ;; *) warn "raport ei asu oodatud XDG olekukaustas" ;; esac

if [ -n "$STUDENT_SCRIPT" ]; then
    if [ -r "$STUDENT_SCRIPT" ] && bash -n "$STUDENT_SCRIPT"; then
        ok "õppija skript läbib bash -n kontrolli: $STUDENT_SCRIPT"
        if have shellcheck; then
            shellcheck "$STUDENT_SCRIPT" >/dev/null 2>&1 \
                && ok "õppija skript läbib shellcheck kontrolli" \
                || warn "shellcheck leidis õppija skriptis parandamist vajavaid kohti"
        else
            warn "shellcheck puudub; staatiline lisakontroll jäi tegemata"
        fi
    else
        fail "õppija skript puudub või bash -n leidis vea: $STUDENT_SCRIPT"
    fi
elif find "${HOME:-/nonexistent}" -maxdepth 3 -type f -name '*.sh' -path '*/ica0001*' -print -quit 2>/dev/null | grep -q .; then
    ok "kasutaja ICA0001 skript leiti; määra täpseks kontrolliks STUDENT_SCRIPT"
else
    warn "kasutaja ICA0001 skripti ei leitud kodukataloogi kolmel esimesel tasemel"
fi

if [ -n "$BACKUP_TARGET" ]; then
    if [ -e "$BACKUP_TARGET" ]; then
        ok "varunduse siht on olemas: $BACKUP_TARGET"
        if [ -f "$BACKUP_TARGET" ] && tar -tf "$BACKUP_TARGET" >/dev/null 2>&1; then
            ok "varunduse siht on loetava sisukorraga tar-arhiiv"
        elif [ -d "$BACKUP_TARGET" ] && [ -r "$BACKUP_TARGET/SHA256SUMS" ]; then
            if (cd "$BACKUP_TARGET" && sha256sum -c SHA256SUMS >/dev/null 2>&1); then
                ok "varukoopia SHA256SUMS kontroll õnnestus"
            else
                fail "varukoopia SHA256SUMS kontroll ebaõnnestus"
            fi
        fi
    else
        fail "kontrollsätetes määratud varunduse siht puudub: $BACKUP_TARGET"
    fi
else
    warn "varunduse sihti pole kontrollsätetes määratud"
fi

if [ -n "$BACKUP_SOURCE" ] && [ -n "$BACKUP_TARGET" ] && have findmnt; then
    source_device="$(findmnt -no SOURCE -T "$BACKUP_SOURCE" 2>/dev/null || true)"
    target_device="$(findmnt -no SOURCE -T "$BACKUP_TARGET" 2>/dev/null || true)"
    if [ -n "$source_device" ] && [ -n "$target_device" ]; then
        [ "$source_device" != "$target_device" ] \
            && ok "lähte- ja varunduse sihtandmed asuvad eri seadmetel" \
            || warn "lähte- ja varunduse sihtandmed paistavad asuvat samal seadmel: $source_device"
    else
        warn "lähte- või sihtseadet ei saanud findmnt abil määrata"
    fi
fi

if [ -n "$BACKUP_SOURCE" ] && [ -n "$RESTORE_TARGET" ]; then
    if [ -e "$BACKUP_SOURCE" ] && [ -e "$RESTORE_TARGET" ]; then
        if diff -qr -- "$BACKUP_SOURCE" "$RESTORE_TARGET" >/dev/null 2>&1; then
            ok "proovitaaste sisu vastab lähteandmetele"
        else
            fail "proovitaaste sisu erineb lähteandmetest"
        fi
    else
        fail "lähteandmed või proovitaaste puuduvad; võrdlust ei saanud teha"
    fi
fi

finish_report
