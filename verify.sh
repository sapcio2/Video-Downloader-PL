#!/usr/bin/env bash
set -u

APP_NAME="Video Downloader PL 2.0"
APP_DIR="${HOME}/.local/share/video-downloader-pl-2.0"
APP_FILE="${APP_DIR}/app.py"
LAUNCHER="${HOME}/.local/bin/video-downloader-pl-2.0"
DESKTOP_FILE="${HOME}/.local/share/applications/video-downloader-pl-2.0.desktop"

PASS=0
FAIL=0
WARN=0

pass() {
    printf '  [OK]   %s\n' "$1"
    PASS=$((PASS + 1))
}

fail() {
    printf '  [BLAD] %s\n' "$1"
    FAIL=$((FAIL + 1))
}

warn() {
    printf '  [UWAGA] %s\n' "$1"
    WARN=$((WARN + 1))
}

check_command() {
    local command_name="$1"
    local label="$2"

    if command -v "$command_name" >/dev/null 2>&1; then
        pass "$label"
    else
        fail "$label — nie znaleziono polecenia: $command_name"
    fi
}

printf '\n%s — kontrola instalacji\n' "$APP_NAME"
printf '%s\n\n' '----------------------------------------'

# Aplikacja i pliki uruchomieniowe
if [[ -f "$APP_FILE" ]]; then
    pass "Plik aplikacji istnieje: $APP_FILE"
else
    fail "Brak pliku aplikacji: $APP_FILE"
fi

if [[ -x "$LAUNCHER" ]]; then
    pass "Launcher istnieje i jest wykonywalny"
elif [[ -f "$LAUNCHER" ]]; then
    warn "Launcher istnieje, ale nie ma prawa wykonywania"
else
    fail "Brak launchera: $LAUNCHER"
fi

if [[ -f "$DESKTOP_FILE" ]]; then
    pass "Skrót aplikacji w menu Ubuntu istnieje"
else
    warn "Brak skrótu w menu Ubuntu"
fi

# Python i składnia aplikacji
if command -v python3 >/dev/null 2>&1; then
    pass "Python 3: $(python3 --version 2>&1)"

    if [[ -f "$APP_FILE" ]]; then
        if python3 -m py_compile "$APP_FILE" >/dev/null 2>&1; then
            pass "Składnia app.py jest poprawna"
        else
            fail "Błąd składni w app.py — sprawdź plik aplikacji"
        fi
    fi

    if python3 -c 'import tkinter' >/dev/null 2>&1; then
        pass "Moduł Tkinter jest dostępny"
    else
        fail "Brak modułu Tkinter (pakiet python3-tk)"
    fi
else
    fail "Nie znaleziono Python 3"
fi

# yt-dlp — instalacja Snap lub inna dostępna w PATH
if [[ -x /snap/bin/yt-dlp ]]; then
    pass "yt-dlp dostępny: $(/snap/bin/yt-dlp --version 2>/dev/null || echo 'wersja nieznana')"
elif command -v yt-dlp >/dev/null 2>&1; then
    pass "yt-dlp dostępny: $(yt-dlp --version 2>/dev/null || echo 'wersja nieznana')"
else
    fail "Nie znaleziono yt-dlp"
fi

# FFmpeg
if command -v ffmpeg >/dev/null 2>&1; then
    FFMPEG_VERSION="$(ffmpeg -version 2>/dev/null | head -n 1)"
    pass "FFmpeg dostępny: ${FFMPEG_VERSION:-wersja nieznana}"
else
    fail "Nie znaleziono FFmpeg"
fi

# Podsumowanie
printf '\n%s\n' '----------------------------------------'
printf 'WYNIK: %d OK, %d BŁĄD, %d UWAGA\n' "$PASS" "$FAIL" "$WARN"

if (( FAIL > 0 )); then
    printf 'Instalacja wymaga poprawy.\n\n'
    exit 1
fi

printf 'Podstawowa kontrola zakończona pomyślnie.\n\n'
exit 0
