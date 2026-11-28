cd ~/Dokumenty/Video-Downloader-PL

python3 - <<'PY'
from pathlib import Path

p = Path("README.md")
s = p.read_text(encoding="utf-8")

marker = "Interfejs aplikacji jest w języku polskim. Program został przygotowany z myślą o użytkownikach, którzy chcą pobierać materiały bez konieczności korzystania z terminala."

if marker not in s:
    raise SystemExit("Nie znaleziono oczekiwanego opisu. README nie zostało zmienione.")

image = """

## Zrzut ekranu

![Video Downloader PL – główne okno aplikacji](screenshot.png)
"""

if "![Video Downloader PL" not in s:
    s = s.replace(marker, marker + image)

coffee = """
## ☕ Wesprzyj projekt

Jeśli Video Downloader PL jest dla Ciebie przydatny i chcesz wesprzeć jego dalszy rozwój, możesz postawić mi wirtualną kawę.

Każde wsparcie pomaga rozwijać projekt, poprawiać jego działanie i dodawać nowe funkcje.

[![Postaw mi kawę](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-Wesprzyj%20projekt-FFDD00?style=for-the-badge&logo=buy-me-a-coffee&logoColor=black)](https://buymeacoffee.com/inwestor5)

Dziękuję za wsparcie! ❤️
"""

if "buymeacoffee.com/inwestor5" not in s:
    s = s.rstrip() + "\n\n" + coffee

p.write_text(s, encoding="utf-8")
print("README zaktualizowane.")
PY
