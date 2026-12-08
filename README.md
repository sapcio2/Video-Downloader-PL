> ## ⬇️ Pobierz Video Downloader PL 2.0
>
> **[PRZEJDŹ DO POBIERANIA — VIDEO DOWNLOADER PL 2.0](https://github.com/sapcio2/Video-Downloader-PL/releases/latest)**
>
> Gotowe pliki aplikacji i instalatora znajdziesz w sekcji **Assets** na stronie wydania.
> 
# Video Downloader PL 2.0

Prosta aplikacja desktopowa z polskim interfejsem graficznym do pobierania materiałów wideo za pomocą `yt-dlp`.

![Video Downloader PL 2.0 – główne okno aplikacji](screenshot.png)

## Najważniejsze funkcje

- Pobieranie wielu materiałów z kolejki – jeden po drugim.
- Wklejanie wielu adresów URL (każdy w osobnej linii).
- Import listy adresów z pliku TXT.
- Automatyczne pomijanie powtarzających się adresów URL w kolejce.
- Usuwanie zaznaczonych pozycji, czyszczenie kolejki i usuwanie zakończonych zadań.
- Osobny status każdego zadania: oczekuje, pobieranie, zakończono, błąd lub anulowano.
- Pasek postępu dla pobieranego pliku oraz postęp całej kolejki.
- Wyświetlanie procentowego postępu, prędkości pobierania i szacowanego czasu do zakończenia (ETA).
- Możliwość anulowania pobierania i zatrzymania kolejki.
- Wybór jakości: najlepsza dostępna, 1080p lub 720p.
- Wybór formatu: MP4 lub MKV.
- Wybór folderu docelowego.
- Przewijane okno aplikacji z paskiem przewijania i obsługą kółka myszy.
- Wykorzystanie FFmpeg do remuksowania materiału do wybranego kontenera, gdy jest to potrzebne.

## Wymagania

- Ubuntu 26.04 LTS lub kompatybilna dystrybucja Linux.
- Python 3.
- Tkinter.
- FFmpeg.
- Snap.
- `yt-dlp` zainstalowany jako pakiet Snap.

## Instalacja zależności

Otwórz terminal i wykonaj:

```bash
sudo apt update
sudo apt install -y snapd ffmpeg python3-tk
```

Jeżeli `yt-dlp` nie jest jeszcze zainstalowany:

```bash
sudo snap install yt-dlp
```

Aplikacja korzysta z programu:

```text
/snap/bin/yt-dlp
```

## Instalacja aplikacji

1. Pobierz lub sklonuj repozytorium.
2. Otwórz terminal w katalogu `Video-Downloader-PL-2.0`.
3. Nadaj skryptom prawa do uruchamiania:

```bash
chmod +x install.sh verify.sh
```

4. Uruchom instalator jako zwykły użytkownik (bez `sudo`):

```bash
./install.sh
```

Instalator może poprosić o hasło administratora podczas instalowania pakietów systemowych. Sama aplikacja jest instalowana w katalogu użytkownika i nie wymaga uruchamiania jako root.

## Uruchamianie

Po instalacji aplikację można uruchomić z menu aplikacji albo poleceniem:

```bash
video-downloader-pl-2.0
```

## Weryfikacja instalacji

W katalogu projektu uruchom:

```bash
./verify.sh
```

Skrypt sprawdza między innymi obecność aplikacji, launchera, Pythona, Tkintera, `yt-dlp` i FFmpeg oraz poprawność składni pliku aplikacji.

Jeżeli system zgłosi brak uprawnień do uruchomienia skryptu, wykonaj:

```bash
chmod +x verify.sh
./verify.sh
```

Można też uruchomić go bezpośrednio przez Bash:

```bash
bash verify.sh
```

## Gdzie instalowana jest aplikacja?

- Pliki aplikacji: `~/.local/share/video-downloader-pl-2.0/`
- Launcher: `~/.local/bin/video-downloader-pl-2.0`
- Skrót w menu: `~/.local/share/applications/video-downloader-pl-2.0.desktop`

Instalacja wersji 2.0 używa osobnych ścieżek i nie powinna nadpisywać instalacji Video Downloader PL 1.0.

## Rozwiązywanie problemów

Sprawdź, czy `yt-dlp` działa:

```bash
/snap/bin/yt-dlp --version
```

Sprawdź FFmpeg:

```bash
ffmpeg -version
```

Sprawdź Tkinter:

```bash
python3 -c "import tkinter; print('Tkinter OK')"
```

Jeżeli aplikacja nie uruchamia się z menu, spróbuj uruchomić ją z terminala:

```bash
video-downloader-pl-2.0
```

## Odpowiedzialność za pobierane materiały

Użytkownik odpowiada za przestrzeganie praw autorskich, regulaminów serwisów i obowiązujących przepisów. Pobieraj wyłącznie materiały, do których masz odpowiednie uprawnienia. Projekt nie służy do obchodzenia DRM, zabezpieczeń ani ograniczeń logowania.

## Wykorzystane projekty

Aplikacja korzysta z następujących otwartych projektów:

- [yt-dlp](https://github.com/yt-dlp/yt-dlp)
- [FFmpeg](https://ffmpeg.org/)
- [Python](https://www.python.org/)

## Licencja

Projekt jest udostępniany na licencji MIT. Szczegóły znajdują się w pliku `LICENSE`.

## ☕ Wesprzyj projekt

Jeśli aplikacja jest dla Ciebie przydatna, możesz wesprzeć jej rozwój, stawiając mi kawę:

[![Postaw mi kawę](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-Wesprzyj%20projekt-FFDD00?style=for-the-badge&logo=buy-me-a-coffee&logoColor=black)](https://buymeacoffee.com/inwestor5)

Dziękuję za każde wsparcie!

---

**Video Downloader PL 2.0** – prosty sposób na pobieranie materiałów wideo w systemie Linux.
