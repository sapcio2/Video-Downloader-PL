#!/usr/bin/env bash
set -Eeuo pipefail

APP_NAME="Video Downloader PL 2.0"
APP_DIR="${HOME}/.local/share/video-downloader-pl-2.0"
BIN_DIR="${HOME}/.local/bin"
APPLICATIONS_DIR="${HOME}/.local/share/applications"
LAUNCHER="${BIN_DIR}/video-downloader-pl-2.0"
DESKTOP_FILE="${APPLICATIONS_DIR}/video-downloader-pl-2.0.desktop"

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
SOURCE_APP="${SCRIPT_DIR}/app-2.0-debian.py"

echo "=========================================="
echo " Instalator Video Downloader PL 2.0"
echo " Debian / Ubuntu - wersja APT"
echo "=========================================="
echo

if [[ ! -f "${SOURCE_APP}" ]]; then
    echo "BLAD: Nie znaleziono app-2.0-debian.py."
    echo "Umiesc plik aplikacji w tym samym katalogu co install-debian.sh."
    exit 1
fi

if ! command -v sudo >/dev/null 2>&1; then
    echo "BLAD: Brak polecenia sudo."
    exit 1
fi

echo "[1/5] Aktualizacja listy pakietow..."
sudo apt-get update

echo
echo "[2/5] Instalowanie wymaganych pakietow..."
sudo apt-get install -y ffmpeg python3-tk xdg-user-dirs yt-dlp

echo
echo "[3/5] Sprawdzanie zaleznosci..."
if ! command -v yt-dlp >/dev/null 2>&1; then
    echo "BLAD: yt-dlp nie jest dostepny po instalacji."
    exit 1
fi
if ! command -v ffmpeg >/dev/null 2>&1; then
    echo "BLAD: FFmpeg nie jest dostepny po instalacji."
    exit 1
fi
if ! python3 -c "import tkinter" >/dev/null 2>&1; then
    echo "BLAD: Python Tkinter nie jest dostepny."
    exit 1
fi

echo "yt-dlp: $(command -v yt-dlp)"
echo "FFmpeg: $(command -v ffmpeg)"
echo "Python: $(python3 --version)"

echo
echo "[4/5] Instalowanie aplikacji..."
mkdir -p "${APP_DIR}" "${BIN_DIR}" "${APPLICATIONS_DIR}"
install -m 0644 "${SOURCE_APP}" "${APP_DIR}/app.py"

cat > "${LAUNCHER}" <<EOF
#!/usr/bin/env bash
set -e
export PATH="${HOME}/.local/bin:/usr/local/bin:/usr/bin:/bin:/snap/bin"
exec /usr/bin/python3 "${APP_DIR}/app.py" "\$@"
EOF
chmod 0755 "${LAUNCHER}"

echo
echo "[5/5] Tworzenie skrotu w menu..."
cat > "${DESKTOP_FILE}" <<EOF
[Desktop Entry]
Version=1.0
Type=Application
Name=Video Downloader PL 2.0
Comment=Pobieranie materialow wideo za pomoca yt-dlp
Exec=${LAUNCHER}
TryExec=${LAUNCHER}
Icon=video-x-generic
Terminal=false
Categories=AudioVideo;Network;
StartupNotify=true
EOF
chmod 0644 "${DESKTOP_FILE}"

if command -v update-desktop-database >/dev/null 2>&1; then
    update-desktop-database "${APPLICATIONS_DIR}" >/dev/null 2>&1 || true
fi

echo
echo "=========================================="
echo " INSTALACJA ZAKONCZONA"
echo "=========================================="
echo "Aplikacja: ${APP_DIR}/app.py"
echo "Launcher:  ${LAUNCHER}"
echo "Menu:      ${DESKTOP_FILE}"
echo
echo "Uruchom z menu: Video Downloader PL 2.0"
echo "Lub poleceniem: ${LAUNCHER}"
echo
echo "Instalator nie wymaga Snap ani pip."
