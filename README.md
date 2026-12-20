> ## ⬇️ Pobierz Video Downloader PL 2.0
>
> **[PRZEJDŹ DO POBIERANIA — VIDEO DOWNLOADER PL 2.0](https://github.com/sapcio2/Video-Downloader-PL/releases/latest)**
>
> Gotowe pliki aplikacji i instalatora znajdziesz w sekcji **Assets** na stronie wydania.
> 
# Video Downloader PL 2.0

Prosta aplikacja desktopowa z polskim interfejsem graficznym do pobierania materiałów wideo za pomocą `yt-dlp`.

![Video Downloader PL 2.0 – główne okno aplikacji](screenshot.png)

## ⬇️ Pobieranie

**[Pobierz Video Downloader PL 2.0 – najnowsze wydanie](https://github.com/sapcio2/Video-Downloader-PL/releases/latest)**

W sekcji **Assets** pobierz dwa pliki:

- `app-2.0.py`
- `install.sh`

Umieść oba pliki w tym samym katalogu. Nie trzeba pobierać całego repozytorium.

## Instalacja na Debianie 13 (bez Snap)

Dla Debiana przygotowano osobny wariant instalatora, który korzysta z pakietów APT. Nie wymaga Snap ani instalowania pakietów Python przez pip.

Pobierz oba pliki:

- [app-2.0-debian.py](https://raw.githubusercontent.com/sapcio2/Video-Downloader-PL/main/app-2.0-debian.py)
- [install-debian.sh](https://raw.githubusercontent.com/sapcio2/Video-Downloader-PL/main/install-debian.sh)

Umieść oba pliki w tym samym katalogu, otwórz terminal w tym katalogu i wykonaj:

```bash
chmod +x install-debian.sh
./install-debian.sh
```

Instalator doinstaluje przez APT: `yt-dlp`, `ffmpeg`, `python3-tk` oraz `xdg-user-dirs`. Poprosi o hasło administratora przez `sudo`. Aplikacja zostanie zainstalowana w katalogu użytkownika i będzie dostępna z menu jako **Video Downloader PL 2.0**.

Uruchomienie z terminala:

```bash
~/.local/bin/video-downloader-pl-2.0
```

## Najważniejsze funkcje

- Pobieranie wielu materiałów z kolejki – jeden po drugim.
- Wklejanie wielu adresów URL (każdy w osobnej linii).
- Import listy adresów z pliku TXT.
- Automatyczne pomijanie powtarzających się adresów URL w kolejce.
- Usuwanie zaznaczonych pozycji, czyszczenie kolejki i usuwanie zakończonych zadań.
- Osobny status każdego zadania: oczekuje, pobieranie, zakończono, błąd lub anulowano.
- Pasek postępu aktualnie pobieranego pliku.
- Wyświetlanie procentowego postępu, prędkości pobierania i szacowanego czasu do zakończenia (ETA).
- Możliwość anulowania pobierania i zatrzymania kolejki.
- Wybór jakości: najlepsza dostępna, 1080p lub 720p.
- Wybór formatu: MP4 lub MKV.
- Wybór folderu docelowego.
- Przewijane okno aplikacji z paskiem przewijania i obsługą kółka myszy.
- Wykorzystanie FFmpeg do remuksowania materiału do wybranego kontenera, gdy jest to potrzebne.

## Wymagania

- Ubuntu 26.04 LTS lub kompatybilna dystrybucja Linux.
- Połączenie z internetem podczas instalacji i pobierania materiałów.
- Konto użytkownika z możliwością podania hasła administratora, gdy instalator będzie instalował pakiety systemowe.

Instalator przygotowuje wymagane zależności, w tym FFmpeg, Tkinter i `yt-dlp` (Snap).

## Instalacja

1. Pobierz z sekcji **Assets** pliki `app-2.0.py` oraz `install.sh`.
2. Umieść oba pliki w jednym katalogu.
3. Otwórz terminal w tym katalogu.
4. Nadaj instalatorowi prawo do uruchamiania:

   ```bash
   chmod +x install.sh
   ```

5. Uruchom instalator jako zwykły użytkownik – bez `sudo`:

   ```bash
   ./install.sh
   ```

Instalator może poprosić o hasło administratora podczas instalowania pakietów systemowych. Sama aplikacja jest instalowana w katalogu użytkownika i nie wymaga uruchamiania jako administrator.

## Uruchamianie

Po instalacji aplikację można uruchomić z menu aplikacji albo poleceniem:

```bash
video-downloader-pl-2.0
```

## Gdzie instalowana jest aplikacja?

- Pliki aplikacji: `~/.local/share/video-downloader-pl-2.0/`
- Launcher: `~/.local/bin/video-downloader-pl-2.0`
- Skrót w menu: `~/.local/share/applications/video-downloader-pl-2.0.desktop`

Instalacja wersji 2.0 używa osobnych ścieżek i nie powinna nadpisywać instalacji Video Downloader PL 1.0.

## Rozwiązywanie problemów

Jeżeli aplikacja nie uruchamia się z menu, otwórz terminal i uruchom:

```bash
video-downloader-pl-2.0
```

Możesz też sprawdzić, czy wymagane programy są dostępne:

```bash
/snap/bin/yt-dlp --version
ffmpeg -version
python3 -c "import tkinter; print('Tkinter OK')"
```

Jeżeli polecenie `video-downloader-pl-2.0` nie zostanie znalezione, sprawdź, czy katalog `~/.local/bin` jest dostępny w zmiennej `PATH`. Po instalacji może być konieczne ponowne otwarcie terminala lub ponowne zalogowanie się.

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
