
#!/usr/bin/env bash
set -uo pipefail

APP_DIR="$HOME/.local/share/video-downloader-pl"
BIN_DIR="$HOME/.local/bin"

PASS=0
FAIL=0
WARN=0

ok() {
    echo "[OK]     $1"
    PASS=$((PASS + 1))
}

error() {
    echo "[BLAD]   $1"
    FAIL=$((FAIL + 1))
}

warning() {
    echo "[UWAGA]  $1"
    WARN=$((WARN + 1))
}

echo "=========================================="
echo " VIDEO DOWNLOADER PL - WERYFIKACJA"
echo "=========================================="
echo

# 1. System
if [[ -f /etc/os-release ]]; then
    . /etc/os-release
    echo "System: $PRETTY_NAME"
    if [[ "$ID" == "ubuntu" ]]; then
        ok "System Ubuntu"
    else
        warning "System nie jest Ubuntu"
    fi
else
    error "Nie mozna ustalic systemu"
fi

echo
echo "--- ZALEZNOSCI ---"

# 2. Snap
if command -v snap >/dev/null 2>&1; then
    ok "Snap jest dostepny"
else
    error "Brak Snap"
fi

# 3. yt-dlp
if [[ -x /snap/bin/yt-dlp ]]; then
    YTDLP_VERSION=$(/snap/bin/yt-dlp --version 2>/dev/null || true)
    if [[ -n "$YTDLP_VERSION" ]]; then
        ok "yt-dlp: $YTDLP_VERSION"
    else
        error "yt-dlp istnieje, ale nie uruchamia sie"
    fi
else
    error "Brak /snap/bin/yt-dlp"
fi

# 4. FFmpeg
if command -v ffmpeg >/dev/null 2>&1; then
    FFMPEG_VERSION=$(ffmpeg -version 2>/dev/null | head -n 1)
    ok "FFmpeg: $FFMPEG_VERSION"
else
    error "Brak FFmpeg"
fi

# 5. Python
if command -v python3 >/dev/null 2>&1; then
    PYTHON_VERSION=$(python3 --version 2>&1)
    ok "$PYTHON_VERSION"
else
    error "Brak Python 3"
fi

# 6. Tkinter
if python3 -c "import tkinter" >/dev/null 2>&1; then
    ok "Python Tkinter"
else
    error "Brak Python Tkinter"
fi

echo
echo "--- PLIKI APLIKACJI ---"

# 7. app.py
if [[ -f "$APP_DIR/app.py" ]]; then
    ok "app.py znajduje sie w katalogu aplikacji"
else
    error "Brak app.py w $APP_DIR"
fi

# 8. Launcher
if [[ -x "$BIN_DIR/video-downloader-pl" ]]; then
    ok "Program uruchamiajacy istnieje"
else
    error "Brak programu uruchamiajacego"
fi

# 9. Ikona menu
if [[ -f "$HOME/.local/share/applications/video-downloader-pl.desktop" ]]; then
    ok "Wpis aplikacji w menu Ubuntu"
else
    error "Brak wpisu aplikacji w menu Ubuntu"
fi

# 10. Uprawnienia
if [[ -d "$APP_DIR" && -r "$APP_DIR/app.py" ]]; then
    ok "Uprawnienia do plikow aplikacji"
else
    error "Brak dostepu do plikow aplikacji"
fi

echo
echo "=========================================="
echo " PODSUMOWANIE"
echo "=========================================="
echo "Poprawne: $PASS"
echo "Bledy:    $FAIL"
echo "Uwagi:    $WARN"
echo

if [[ "$FAIL" -eq 0 ]]; then
    echo "WYNIK: WSZYSTKIE TESTY ZAKONCZONE POPRAWNIE"
    exit 0
else
    echo "WYNIK: WYKRYTO PROBLEMY"
    echo "Sprawdz komunikaty [BLAD] powyzej."
    exit 1
fi

