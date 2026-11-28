
#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import re
import queue
import shutil
import subprocess
import threading
import tkinter as tk

from pathlib import Path
from tkinter import ttk, filedialog, messagebox
from urllib.parse import urlparse


APP_NAME = "Video Downloader PL"
YTDLP = "/snap/bin/yt-dlp"


def default_download_folder():
    """Ustal domyslny folder pobierania."""
    try:
        result = subprocess.run(
            ["xdg-user-dir", "DOWNLOAD"],
            capture_output=True,
            text=True,
            timeout=3
        )
        folder = Path(result.stdout.strip()).expanduser()
        if result.returncode == 0 and folder.is_dir():
            return folder
    except Exception:
        pass

    for name in ("Pobrane", "Downloads"):
        folder = Path.home() / name
        if folder.is_dir():
            return folder

    return Path.home()


class VideoDownloader:

    def __init__(self, root):
        self.root = root
        self.root.title(APP_NAME)
        self.root.geometry("720x540")
        self.root.minsize(580, 460)

        self.events = queue.Queue()
        self.process = None
        self.worker = None
        self.cancel_requested = False
        self.running = False

        self.destination = tk.StringVar(
            value=str(default_download_folder())
        )
        self.quality = tk.StringVar(
            value="Najlepsza dostepna"
        )
        self.container = tk.StringVar(value="MP4")
        self.status = tk.StringVar(value="Gotowy do pracy")
        self.progress = tk.DoubleVar(value=0)

        self.build_interface()
        self.root.after(100, self.process_events)
        self.root.protocol("WM_DELETE_WINDOW", self.close)

    def build_interface(self):

        main = ttk.Frame(self.root, padding=18)
        main.pack(fill="both", expand=True)

        ttk.Label(
            main,
            text="VIDEO DOWNLOADER PL",
            font=("TkDefaultFont", 18, "bold")
        ).pack(anchor="w")

        ttk.Label(
            main,
            text="Pobieranie materialow wideo",
        ).pack(anchor="w", pady=(3, 18))

        ttk.Label(main, text="Adres URL filmu").pack(anchor="w")

        url_frame = ttk.Frame(main)
        url_frame.pack(fill="x", pady=(5, 14))

        self.url_entry = ttk.Entry(url_frame)
        self.url_entry.pack(side="left", fill="x", expand=True)

        ttk.Button(
            url_frame,
            text="Wklej",
            command=self.paste_url
        ).pack(side="left", padx=(7, 0))

        options = ttk.Frame(main)
        options.pack(fill="x")

        quality_frame = ttk.Frame(options)
        quality_frame.pack(
            side="left",
            fill="x",
            expand=True,
            padx=(0, 10)
        )

        ttk.Label(quality_frame, text="Jakosc").pack(anchor="w")

        ttk.Combobox(
            quality_frame,
            textvariable=self.quality,
            state="readonly",
            values=[
                "Najlepsza dostepna",
                "1080p lub mniej",
                "720p lub mniej"
            ]
        ).pack(fill="x", pady=(5, 0))

        format_frame = ttk.Frame(options)
        format_frame.pack(
            side="left",
            fill="x",
            expand=True
        )

        ttk.Label(format_frame, text="Format").pack(anchor="w")

        ttk.Combobox(
            format_frame,
            textvariable=self.container,
            state="readonly",
            values=["MP4", "MKV"]
        ).pack(fill="x", pady=(5, 0))

        ttk.Label(
            main,
            text="Folder zapisu"
        ).pack(anchor="w", pady=(15, 5))

        folder_frame = ttk.Frame(main)
        folder_frame.pack(fill="x")

        ttk.Entry(
            folder_frame,
            textvariable=self.destination
        ).pack(side="left", fill="x", expand=True)

        ttk.Button(
            folder_frame,
            text="Wybierz...",
            command=self.choose_folder
        ).pack(side="left", padx=(7, 0))

        buttons = ttk.Frame(main)
        buttons.pack(fill="x", pady=(18, 12))

        self.download_button = ttk.Button(
            buttons,
            text="POBIERZ FILM",
            command=self.start_download
        )
        self.download_button.pack(side="left")

        self.cancel_button = ttk.Button(
            buttons,
            text="ANULUJ",
            command=self.cancel_download,
            state="disabled"
        )
        self.cancel_button.pack(side="left", padx=8)

        ttk.Label(
            main,
            text="Postep pobierania"
        ).pack(anchor="w")

        ttk.Progressbar(
            main,
            variable=self.progress,
            maximum=100
        ).pack(fill="x", pady=(6, 5))

        ttk.Label(
            main,
            textvariable=self.status,
            wraplength=650
        ).pack(anchor="w")

        ttk.Label(
            main,
            text="Informacje"
        ).pack(anchor="w", pady=(15, 5))

        log_frame = ttk.Frame(main)
        log_frame.pack(fill="both", expand=True)

        self.log = tk.Text(
            log_frame,
            height=9,
            wrap="word",
            state="disabled"
        )
        self.log.pack(side="left", fill="both", expand=True)

        scrollbar = ttk.Scrollbar(
            log_frame,
            command=self.log.yview
        )
        scrollbar.pack(side="right", fill="y")

        self.log.configure(yscrollcommand=scrollbar.set)

    def add_log(self, text):

        self.log.configure(state="normal")
        self.log.insert("end", text + "\n")
        self.log.see("end")
        self.log.configure(state="disabled")

    def paste_url(self):

        try:
            value = self.root.clipboard_get()
            self.url_entry.delete(0, "end")
            self.url_entry.insert(0, value.strip())
        except tk.TclError:
            messagebox.showwarning(
                "Schowek",
                "Schowek jest pusty."
            )

    def choose_folder(self):

        folder = filedialog.askdirectory(
            initialdir=self.destination.get()
        )

        if folder:
            self.destination.set(folder)

    def start_download(self):

        if self.running:
            return

        url = self.url_entry.get().strip()
        parsed = urlparse(url)

        if parsed.scheme not in ("http", "https") or not parsed.netloc:
            messagebox.showerror(
                "Blad adresu",
                "Wklej prawidlowy adres zaczynajacy sie od http:// lub https://."
            )
            return

        if not Path(YTDLP).is_file():
            messagebox.showerror(
                "Brak yt-dlp",
                "Nie znaleziono yt-dlp w /snap/bin/yt-dlp.\n"
                "Uruchom instalator install.sh."
            )
            return

        if not shutil.which("ffmpeg"):
            messagebox.showerror(
                "Brak FFmpeg",
                "Nie znaleziono FFmpeg. Zainstaluj go przez APT."
            )
            return

        folder = Path(self.destination.get()).expanduser()

        try:
            folder.mkdir(parents=True, exist_ok=True)
        except OSError as error:
            messagebox.showerror(
                "Blad folderu",
                str(error)
            )
            return

        if self.quality.get() == "1080p lub mniej":
            fmt = (
                "bestvideo[height<=1080]+bestaudio/"
                "best[height<=1080]/best"
            )
        elif self.quality.get() == "720p lub mniej":
            fmt = (
                "bestvideo[height<=720]+bestaudio/"
                "best[height<=720]/best"
            )
        else:
            fmt = "bestvideo+bestaudio/best"

        file_format = self.container.get().lower()

        command = [
            YTDLP,
            "--newline",
            "--no-playlist",
            "--progress",
            "--progress-delta", "1",
            "-f", fmt,
            "--remux-video", file_format,
            "-o",
            str(folder / "%(title).180B [%(id)s].%(ext)s"),
            url
        ]

        self.cancel_requested = False
        self.running = True
        self.progress.set(0)

        self.download_button.configure(state="disabled")
        self.cancel_button.configure(state="normal")

        self.status.set("Rozpoczynanie pobierania...")
        self.add_log("Rozpoczynam pobieranie.")
        self.add_log("Format: " + file_format.upper())

        self.worker = threading.Thread(
            target=self.download_worker,
            args=(command,),
            daemon=True
        )
        self.worker.start()

    def download_worker(self, command):

        try:
            self.process = subprocess.Popen(
                command,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1
            )

            for line in self.process.stdout:

                line = line.rstrip()

                if not line:
                    continue

                self.events.put(("log", line))

                match = re.search(
                    r"\[download\]\s+(\d+(?:\.\d+)?)%",
                    line
                )

                if match:
                    value = float(match.group(1))
                    self.events.put(("progress", value))

            return_code = self.process.wait()

            if self.cancel_requested:
                self.events.put(("finished", "cancelled"))
            elif return_code == 0:
                self.events.put(("finished", "success"))
            else:
                self.events.put(("finished", "error"))

        except Exception as error:
            self.events.put(("log", str(error)))
            self.events.put(("finished", "error"))

        finally:
            self.process = None

    def process_events(self):

        try:
            while True:
                event, value = self.events.get_nowait()

                if event == "log":
                    self.add_log(value)

                elif event == "progress":
                    self.progress.set(value)
                    self.status.set(
                        f"Pobieranie: {value:.1f}%"
                    )

                elif event == "finished":
                    self.running = False

                    self.download_button.configure(
                        state="normal"
                    )
                    self.cancel_button.configure(
                        state="disabled"
                    )

                    if value == "success":
                        self.progress.set(100)
                        self.status.set(
                            "Pobieranie zakonczone pomyslnie."
                        )
                        self.add_log("Gotowe!")

                    elif value == "cancelled":
                        self.status.set(
                            "Pobieranie anulowane."
                        )
                        self.add_log("Pobieranie przerwane.")

                    else:
                        self.status.set(
                            "Wystapil blad pobierania."
                        )
                        self.add_log(
                            "Sprawdz komunikaty powyzej."
                        )

        except queue.Empty:
            pass

        if self.root.winfo_exists():
            self.root.after(100, self.process_events)

    def cancel_download(self):

        self.cancel_requested = True

        if self.process and self.process.poll() is None:
            self.status.set("Anulowanie pobierania...")
            self.process.terminate()

    def close(self):

        if self.running:
            answer = messagebox.askyesno(
                "Zamkniecie programu",
                "Pobieranie trwa. Czy przerwac i zamknac program?"
            )

            if not answer:
                return

            self.cancel_download()

        self.root.destroy()


def main():

    root = tk.Tk()

    try:
        ttk.Style().theme_use("clam")
    except tk.TclError:
        pass

    VideoDownloader(root)
    root.mainloop()


if __name__ == "__main__":
    main()

