#!/usr/bin/env bash
set -Eeuo pipefail

APP_NAME="Video Downloader PL 2.0"
APP_DIR="${HOME}/.local/share/video-downloader-pl-2.0"
BIN_DIR="${HOME}/.local/bin"
APPLICATIONS_DIR="${HOME}/.local/share/applications"
LAUNCHER="${BIN_DIR}/video-downloader-pl-2.0"
DESKTOP_FILE="${APPLICATIONS_DIR}/video-downloader-pl-2.0.desktop"

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"

echo "=========================================="
echo " Instalator Video Downloader PL 2.0"
echo "=========================================="
echo

# Accept either the final name app.py or the current test name app-2.0.py.
if [[ -f "${SCRIPT_DIR}/app.py" ]]; then
    SOURCE_APP="${SCRIPT_DIR}/app.py"
elif [[ -f "${SCRIPT_DIR}/app-2.0.py" ]]; then
    SOURCE_APP="${SCRIPT_DIR}/app-2.0.py"
else
    echo "BLAD: Nie znaleziono app.py ani app-2.0.py."
    echo "Umiesc plik aplikacji w tym samym folderze co install.sh."
    exit 1
fi

if ! command -v sudo >/dev/null 2>&1; then
    echo "BLAD: Brak polecenia sudo. Zainstaluj zaleznosci jako administrator."
    exit 1
fi

echo "[1/5] Instalowanie wymaganych pakietow systemowych..."
sudo apt-get update
sudo apt-get install -y ffmpeg python3-tk snapd

echo
echo "[2/5] Sprawdzanie yt-dlp..."
if [[ ! -x /snap/bin/yt-dlp ]]; then
    sudo snap install yt-dlp
else
    echo "yt-dlp jest juz zainstalowany przez Snap."
fi

if [[ ! -x /snap/bin/yt-dlp ]]; then
    echo "BLAD: Nie znaleziono /snap/bin/yt-dlp po instalacji."
    exit 1
fi

echo
echo "[3/5] Instalowanie aplikacji w osobnym katalogu wersji 2.0..."
mkdir -p "${APP_DIR}" "${BIN_DIR}" "${APPLICATIONS_DIR}"
install -m 0644 "${SOURCE_APP}" "${APP_DIR}/app.py"

echo
echo "[4/5] Tworzenie launchera..."
cat > "${LAUNCHER}" <<EOF
#!/usr/bin/env bash
set -e
export PATH="/snap/bin:\${PATH}"
exec /usr/bin/python3 "${APP_DIR}/app.py" "\$@"
EOF
chmod 0755 "${LAUNCHER}"

echo
echo "[5/5] Dodawanie aplikacji do menu Ubuntu..."
cat > "${DESKTOP_FILE}" <<EOF
[Desktop Entry]
Version=1.0
Type=Application
Name=Video Downloader PL 2.0
Comment=Pobieranie filmow za pomoca yt-dlp
Exec=${LAUNCHER}
Icon=video-x-generic
Terminal=false
Categories=AudioVideo;Network;
StartupNotify=true
EOF
chmod 0644 "${DESKTOP_FILE}"

echo
echo "=========================================="
echo " Instalacja zakonczona."
echo "=========================================="
echo "Aplikacja: ${APP_DIR}/app.py"
echo "Launcher:  ${LAUNCHER}"
echo
echo "Uruchom z menu Ubuntu: Video Downloader PL 2.0"
echo "Mozesz tez uruchomic w terminalu:"
echo "  ${LAUNCHER}"
echo
echo "Wersja 1.0 nie zostala zmieniona."
