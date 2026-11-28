
#!/usr/bin/env bash
set -Eeuo pipefail

APP_NAME="Video Downloader PL"
APP_DIR="$HOME/.local/share/video-downloader-pl"
BIN_DIR="$HOME/.local/bin"
DESKTOP_DIR="$HOME/.local/share/applications"
SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"

echo "======================================"
echo " Instalacja Video Downloader PL"
echo " Ubuntu 26.04 LTS"
echo "======================================"

# Nie instaluj aplikacji na koncie root.
if [[ "$EUID" -eq 0 ]]; then
    echo "BLAD: Uruchom instalator jako zwykly uzytkownik."
    echo "Nie wpisuj sudo przed ./install.sh."
    exit 1
fi

# Sprawdzenie plikow projektu.
if [[ ! -f "$SCRIPT_DIR/app.py" ]]; then
    echo "BLAD: Brak pliku app.py w folderze projektu."
    exit 1
fi

echo "[1/5] Aktualizacja listy pakietow..."
sudo apt update

echo "[2/5] Instalacja wymaganych zaleznosci..."
sudo apt install -y snapd ffmpeg python3-tk

# Sprawdzenie Snap.
if ! command -v snap >/dev/null 2>&1; then
    echo "BLAD: Nie znaleziono polecenia snap."
    exit 1
fi

echo "[3/5] Sprawdzanie yt-dlp..."

if snap list yt-dlp >/dev/null 2>&1; then
    echo "yt-dlp jest juz zainstalowany przez Snap."
    sudo snap refresh yt-dlp
else
    echo "Instalowanie yt-dlp przez Snap..."
    sudo snap install yt-dlp
fi

# Sprawdzenie programu.
if [[ ! -x /snap/bin/yt-dlp ]]; then
    echo "BLAD: Nie znaleziono /snap/bin/yt-dlp."
    exit 1
fi

echo "[4/5] Instalacja aplikacji..."

mkdir -p "$APP_DIR" "$BIN_DIR" "$DESKTOP_DIR"

install -m 644 "$SCRIPT_DIR/app.py" "$APP_DIR/app.py"

cat > "$BIN_DIR/video-downloader-pl" <<EOF
#!/usr/bin/env bash
exec /usr/bin/python3 "$APP_DIR/app.py" "\$@"
EOF

chmod 755 "$BIN_DIR/video-downloader-pl"

echo "[5/5] Tworzenie ikony w menu Ubuntu..."

cat > "$DESKTOP_DIR/video-downloader-pl.desktop" <<EOF
[Desktop Entry]
Version=1.0
Type=Application
Name=Video Downloader PL
Comment=Pobieranie materialow wideo
Exec=$BIN_DIR/video-downloader-pl
Icon=applications-internet
Terminal=false
Categories=Network;AudioVideo;
StartupNotify=true
EOF

chmod 644 "$DESKTOP_DIR/video-downloader-pl.desktop"

echo
echo "======================================"
echo " INSTALACJA ZAKONCZONA"
echo "======================================"
echo "Uruchom Video Downloader PL z menu Ubuntu."
echo
echo "yt-dlp:"
/snap/bin/yt-dlp --version

echo
echo "FFmpeg:"
ffmpeg -version | head -n 1

