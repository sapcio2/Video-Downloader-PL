# Video Downloader PL

Prosty program graficzny dla systemu Ubuntu, umożliwiający pobieranie materiałów wideo z adresów URL za pomocą `yt-dlp`.

Interfejs aplikacji jest w języku polskim. Program został przygotowany z myślą o użytkownikach, którzy chcą pobierać materiały bez konieczności korzystania z terminala.

## Zrzut ekranu

![Video Downloader PL – główne okno aplikacji](screenshot.png)

## Funkcje

- Graficzny interfejs w języku polskim.
- Wklejanie adresu URL ze schowka.
- Wybór jakości:
  - najlepsza dostępna,
  - maksymalnie 1080p,
  - maksymalnie 720p.
- Wybór formatu wynikowego: MP4 lub MKV.
- Wybór folderu docelowego.
- Pasek postępu pobierania.
- Informacje o przebiegu operacji w oknie logu.
- Możliwość anulowania pobierania.
- Automatyczne wykorzystanie FFmpeg do łączenia i remuksowania strumieni audio i wideo.

## Wymagania

- Ubuntu 26.04 LTS lub kompatybilny system Ubuntu.
- Python 3.
- Tkinter.
- FFmpeg.
- Snap.
- yt-dlp.

## Instalacja zależności

Aplikacja korzysta z pakietów Ubuntu oraz wersji `yt-dlp` dostępnej w Snap.

Nie jest wymagane instalowanie pakietów Python przez `pip`.

```bash
sudo apt update
sudo apt install -y snapd ffmpeg python3-tk
```

Następnie zainstaluj yt-dlp:

```bash
sudo snap install yt-dlp
```

Jeżeli yt-dlp jest już zainstalowany, można go zaktualizować:

```bash
sudo snap refresh yt-dlp
```

Aplikacja korzysta z pliku:

```text
/snap/bin/yt-dlp
```

## Instalacja aplikacji

Pobierz projekt z GitHub lub rozpakuj pobrane archiwum.

Otwórz terminal w folderze projektu.

Nadaj uprawnienia skryptom:

```bash
chmod +x install.sh verify.sh
```

Uruchom instalator:

```bash
./install.sh
```

**Ważne:** instalator uruchamiaj jako zwykły użytkownik, nie jako `root`. W razie potrzeby system poprosi o hasło administratora podczas instalacji zależności.

Instalator:
- sprawdza wymagane składniki,
- instaluje FFmpeg i Tkinter,
- instaluje lub aktualizuje yt-dlp przez Snap,
- kopiuje aplikację do katalogu użytkownika,
- tworzy skrót w menu aplikacji.

## Uruchamianie

Po instalacji aplikację można uruchomić z menu systemowego.

Można ją również uruchomić z terminala:

```bash
~/.local/bin/video-downloader-pl
```

## Weryfikacja instalacji

Po zakończeniu instalacji uruchom:

```bash
./verify.sh
```

Skrypt sprawdzi:
- system operacyjny,
- dostępność Snap,
- wersję yt-dlp,
- dostępność FFmpeg,
- działanie Python i Tkinter,
- obecność plików aplikacji,
- obecność skrótu w menu.

Skrypt weryfikacyjny nie wprowadza zmian w systemie.

## Lokalizacja aplikacji

Pliki aplikacji są instalowane w katalogu użytkownika:

```text
~/.local/share/video-downloader-pl/
```

Skrót uruchamiający:

```text
~/.local/bin/video-downloader-pl
```

Skrót menu aplikacji:

```text
~/.local/share/applications/video-downloader-pl.desktop
```

## Rozwiązywanie problemów

### Sprawdzenie yt-dlp

```bash
snap list yt-dlp
```

### Sprawdzenie FFmpeg

```bash
ffmpeg -version
```

### Sprawdzenie Tkinter

```bash
python3 -c "import tkinter; print('Tkinter OK')"
```

### Sprawdzenie lokalizacji yt-dlp

```bash
ls -l /snap/bin/yt-dlp
```

### Ręczne uruchomienie aplikacji

```bash
~/.local/bin/video-downloader-pl
```

Jeżeli aplikacja nie uruchamia się, warto sprawdzić komunikaty błędów w terminalu.

## Bezpieczeństwo i odpowiedzialność

Program jest interfejsem graficznym korzystającym z zewnętrznego narzędzia yt-dlp.

Użytkownik odpowiada za przestrzeganie praw autorskich, warunków korzystania z serwisów oraz obowiązujących przepisów.

Aplikacja nie służy do obchodzenia DRM, zabezpieczeń dostępu ani mechanizmów logowania.

Pobieraj wyłącznie materiały, do których masz odpowiednie uprawnienia i których pobieranie jest dozwolone przez dany serwis.

## Wykorzystane projekty

- [yt-dlp](https://github.com/yt-dlp/yt-dlp)
- [FFmpeg](https://ffmpeg.org/)
- [Python](https://www.python.org/)

Każdy z wymienionych projektów jest rozwijany niezależnie i podlega własnym warunkom licencyjnym.

## Licencja

Projekt Video Downloader PL jest udostępniany na licencji MIT. Szczegóły znajdują się w pliku `LICENSE`.

## ☕ Wesprzyj projekt

Jeśli Video Downloader PL jest dla Ciebie przydatny i chcesz wesprzeć jego dalszy rozwój, możesz postawić mi wirtualną kawę.

Każde wsparcie pomaga rozwijać projekt, poprawiać jego działanie i dodawać nowe funkcje.

[![Postaw mi kawę](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-Wesprzyj%20projekt-FFDD00?style=for-the-badge&logo=buy-me-a-coffee&logoColor=black)](https://buymeacoffee.com/inwestor5)

Dziękuję za wsparcie! ❤️
