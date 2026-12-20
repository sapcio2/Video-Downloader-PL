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
APP_VERSION = "2.0"
YTDLP = shutil.which("yt-dlp") or ("/snap/bin/yt-dlp" if Path("/snap/bin/yt-dlp").is_file() else None)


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


def parse_progress(line):
    """Odczytaj procent, predkosc i ETA z komunikatu yt-dlp."""
    percent_match = re.search(r"\[download\]\s+(\d+(?:\.\d+)?)%", line)
    speed_match = re.search(r"\bat\s+([0-9.]+\s*[KMG]iB/s)", line, re.IGNORECASE)
    eta_match = re.search(r"\bETA\s+(\S+)", line)

    percent = float(percent_match.group(1)) if percent_match else None
    speed = speed_match.group(1).replace(" ", "") if speed_match else None
    eta = eta_match.group(1) if eta_match else None
    return percent, speed, eta


class VideoDownloader:

    def __init__(self, root):
        self.root = root
        self.root.title(f"{APP_NAME} {APP_VERSION}")
        self.root.geometry("850x760")
        self.root.minsize(700, 620)

        self.events = queue.Queue()
        self.queue_items = {}
        self.next_item_id = 1

        self.worker = None
        self.running = False
        self.closing = False

        self.stop_event = threading.Event()
        self.process_lock = threading.Lock()
        self.active_process = None

        self.destination = tk.StringVar(value=str(default_download_folder()))
        self.quality = tk.StringVar(value="Najlepsza dostepna")
        self.container = tk.StringVar(value="MP4")
        self.status = tk.StringVar(value="Dodaj adresy filmow do kolejki.")
        self.progress = tk.DoubleVar(value=0)
        self.progress_details = tk.StringVar(value="Oczekiwanie na pobieranie...")
        self.queue_summary = tk.StringVar(value="Kolejka: 0 pozycji")

        self.build_interface()
        self.root.after(100, self.process_events)
        self.root.protocol("WM_DELETE_WINDOW", self.close)

    
    def build_interface(self):
        outer = ttk.Frame(self.root)
        outer.pack(fill="both", expand=True)

        canvas = tk.Canvas(outer, highlightthickness=0)
        scrollbar = ttk.Scrollbar(
            outer, orient="vertical", command=canvas.yview
        )
        canvas.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        main = ttk.Frame(canvas, padding=16)
        canvas_window = canvas.create_window(
            (0, 0), window=main, anchor="nw"
        )

        def update_scroll_region(event):
            canvas.configure(scrollregion=canvas.bbox("all"))

        def resize_inner_frame(event):
            canvas.itemconfigure(canvas_window, width=event.width)

        main.bind("<Configure>", update_scroll_region)
        canvas.bind("<Configure>", resize_inner_frame)

        self.root.bind_all(
            "<MouseWheel>",
            lambda event: canvas.yview_scroll(
                -1 if event.delta > 0 else 1, "units"
            )
        )
        self.root.bind_all(
            "<Button-4>",
            lambda event: canvas.yview_scroll(-1, "units")
        )
        self.root.bind_all(
            "<Button-5>",
            lambda event: canvas.yview_scroll(1, "units")
        )


        ttk.Label(
            main,
            text="VIDEO DOWNLOADER PL 2.0",
            font=("TkDefaultFont", 18, "bold")
        ).pack(anchor="w")

        ttk.Label(
            main,
            text="Pobieranie pojedynczych filmow i calej kolejki"
        ).pack(anchor="w", pady=(3, 12))

        ttk.Label(main, text="Adresy URL (jeden adres w kazdym wierszu)").pack(anchor="w")

        url_frame = ttk.Frame(main)
        url_frame.pack(fill="x", pady=(5, 6))

        self.url_text = tk.Text(url_frame, height=5, wrap="word")
        self.url_text.pack(side="left", fill="x", expand=True)

        url_scroll = ttk.Scrollbar(url_frame, command=self.url_text.yview)
        url_scroll.pack(side="right", fill="y")
        self.url_text.configure(yscrollcommand=url_scroll.set)

        input_buttons = ttk.Frame(main)
        input_buttons.pack(fill="x", pady=(0, 12))

        ttk.Button(
            input_buttons, text="Wklej ze schowka",
            command=self.paste_urls
        ).pack(side="left")

        ttk.Button(
            input_buttons, text="Wczytaj plik TXT...",
            command=self.load_txt
        ).pack(side="left", padx=6)

        ttk.Button(
            input_buttons, text="Dodaj do kolejki",
            command=self.add_urls
        ).pack(side="left")

        options = ttk.Frame(main)
        options.pack(fill="x")

        quality_frame = ttk.Frame(options)
        quality_frame.pack(side="left", fill="x", expand=True, padx=(0, 10))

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
        format_frame.pack(side="left", fill="x", expand=True)

        ttk.Label(format_frame, text="Format").pack(anchor="w")
        ttk.Combobox(
            format_frame,
            textvariable=self.container,
            state="readonly",
            values=["MP4", "MKV"]
        ).pack(fill="x", pady=(5, 0))

        ttk.Label(main, text="Folder zapisu").pack(anchor="w", pady=(12, 5))

        folder_frame = ttk.Frame(main)
        folder_frame.pack(fill="x")

        ttk.Entry(
            folder_frame, textvariable=self.destination
        ).pack(side="left", fill="x", expand=True)

        ttk.Button(
            folder_frame, text="Wybierz...",
            command=self.choose_folder
        ).pack(side="left", padx=(7, 0))

        ttk.Label(main, text="Kolejka pobierania").pack(anchor="w", pady=(14, 5))

        tree_frame = ttk.Frame(main)
        tree_frame.pack(fill="both", expand=True)

        columns = ("url", "status", "progress")
        self.tree = ttk.Treeview(
            tree_frame,
            columns=columns,
            show="headings",
            height=8,
            selectmode="extended"
        )
        self.tree.heading("url", text="Adres URL")
        self.tree.heading("status", text="Status")
        self.tree.heading("progress", text="Postep")
        self.tree.column("url", width=500, minwidth=250, stretch=True)
        self.tree.column("status", width=115, minwidth=100, stretch=False)
        self.tree.column("progress", width=90, minwidth=75, stretch=False)
        self.tree.pack(side="left", fill="both", expand=True)

        tree_scroll = ttk.Scrollbar(tree_frame, command=self.tree.yview)
        tree_scroll.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=tree_scroll.set)

        queue_buttons = ttk.Frame(main)
        queue_buttons.pack(fill="x", pady=(6, 10))

        ttk.Button(
            queue_buttons, text="Usun zaznaczone",
            command=self.remove_selected
        ).pack(side="left")

        ttk.Button(
            queue_buttons, text="Usun zakonczone",
            command=self.remove_completed
        ).pack(side="left", padx=6)

        ttk.Button(
            queue_buttons, text="Wyczysc kolejke",
            command=self.clear_queue
        ).pack(side="left")

        ttk.Label(
            queue_buttons, textvariable=self.queue_summary
        ).pack(side="right")

        action_frame = ttk.Frame(main)
        action_frame.pack(fill="x", pady=(2, 10))

        self.start_button = ttk.Button(
            action_frame, text="ROZPOCZNIJ KOLEJKE",
            command=self.start_queue
        )
        self.start_button.pack(side="left")

        self.cancel_button = ttk.Button(
            action_frame, text="ANULUJ KOLEJKE",
            command=self.cancel_queue, state="disabled"
        )
        self.cancel_button.pack(side="left", padx=8)

        ttk.Label(main, text="Postep aktualnego pobierania").pack(anchor="w")

        ttk.Progressbar(
            main, variable=self.progress, maximum=100
        ).pack(fill="x", pady=(6, 4))

        ttk.Label(
            main, textvariable=self.progress_details
        ).pack(anchor="w")

        ttk.Label(
            main, textvariable=self.status, wraplength=800
        ).pack(anchor="w", pady=(5, 8))

        ttk.Label(main, text="Informacje").pack(anchor="w", pady=(5, 4))

        log_frame = ttk.Frame(main)
        log_frame.pack(fill="both", expand=True)

        self.log = tk.Text(
            log_frame, height=7, wrap="word", state="disabled"
        )
        self.log.pack(side="left", fill="both", expand=True)

        log_scroll = ttk.Scrollbar(log_frame, command=self.log.yview)
        log_scroll.pack(side="right", fill="y")
        self.log.configure(yscrollcommand=log_scroll.set)

    def add_log(self, text):
        self.log.configure(state="normal")
        self.log.insert("end", str(text) + "\n")
        self.log.see("end")
        self.log.configure(state="disabled")

    def paste_urls(self):
        try:
            value = self.root.clipboard_get()
            self.url_text.insert("insert", value.strip() + "\n")
        except tk.TclError:
            messagebox.showwarning("Schowek", "Schowek jest pusty.")

    def load_txt(self):
        filename = filedialog.askopenfilename(
            title="Wybierz plik z lista adresow",
            filetypes=[("Pliki tekstowe", "*.txt"), ("Wszystkie pliki", "*.*")]
        )
        if not filename:
            return

        try:
            data = Path(filename).read_text(encoding="utf-8-sig")
        except UnicodeDecodeError:
            try:
                data = Path(filename).read_text(encoding="cp1250")
            except Exception as error:
                messagebox.showerror("Blad pliku", str(error))
                return
        except OSError as error:
            messagebox.showerror("Blad pliku", str(error))
            return

        self.url_text.insert("end", data.rstrip() + "\n")
        self.add_log(f"Wczytano liste z pliku: {Path(filename).name}")

    def choose_folder(self):
        folder = filedialog.askdirectory(initialdir=self.destination.get())
        if folder:
            self.destination.set(folder)

    @staticmethod
    def valid_url(url):
        parsed = urlparse(url)
        return parsed.scheme in ("http", "https") and bool(parsed.netloc)

    def add_urls(self):
        if self.running:
            return

        raw_text = self.url_text.get("1.0", "end").strip()
        if not raw_text:
            messagebox.showinfo("Brak adresow", "Wklej adresy URL lub wczytaj plik TXT.")
            return

        existing = {item["url"] for item in self.queue_items.values()}
        added = 0
        invalid = []

        for raw_line in raw_text.splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#"):
                continue

            # Akceptuj takze kilka adresow w jednej linii.
            candidates = re.split(r"\s+", line)
            for url in candidates:
                url = url.strip().strip("\"'")
                if not url:
                    continue
                if not self.valid_url(url):
                    invalid.append(url)
                    continue
                if url in existing:
                    continue

                item_id = str(self.next_item_id)
                self.next_item_id += 1
                self.queue_items[item_id] = {
                    "url": url,
                    "status": "Oczekuje",
                    "progress": "—"
                }
                self.tree.insert(
                    "", "end", iid=item_id,
                    values=(url, "Oczekuje", "—")
                )
                existing.add(url)
                added += 1

        self.url_text.delete("1.0", "end")
        self.update_queue_summary()

        if added:
            self.add_log(f"Dodano do kolejki: {added} adres(ow).")
        if invalid:
            self.add_log(f"Pominieto nieprawidlowe wpisy: {len(invalid)}.")
            messagebox.showwarning(
                "Nieprawidlowe adresy",
                f"Pominieto {len(invalid)} wpis(ow), ktore nie sa poprawnymi adresami http/https."
            )
        if not added and not invalid:
            messagebox.showinfo("Kolejka", "Te adresy sa juz w kolejce.")

    def update_queue_summary(self):
        total = len(self.queue_items)
        waiting = sum(1 for x in self.queue_items.values() if x["status"] == "Oczekuje")
        done = sum(1 for x in self.queue_items.values() if x["status"] == "Zakonczono")
        failed = sum(1 for x in self.queue_items.values() if x["status"] == "Blad")
        cancelled = sum(1 for x in self.queue_items.values() if x["status"] == "Anulowano")
        self.queue_summary.set(
            f"Razem: {total} | Oczekuje: {waiting} | OK: {done} | Bledy: {failed} | Anulowano: {cancelled}"
        )

    def update_tree_item(self, item_id):
        item = self.queue_items.get(item_id)
        if item and self.tree.exists(item_id):
            self.tree.item(
                item_id,
                values=(item["url"], item["status"], item["progress"])
            )
        self.update_queue_summary()

    def remove_selected(self):
        if self.running:
            return
        for item_id in self.tree.selection():
            self.queue_items.pop(item_id, None)
            if self.tree.exists(item_id):
                self.tree.delete(item_id)
        self.update_queue_summary()

    def remove_completed(self):
        if self.running:
            return
        for item_id, item in list(self.queue_items.items()):
            if item["status"] in ("Zakonczono", "Blad", "Anulowano"):
                self.queue_items.pop(item_id, None)
                if self.tree.exists(item_id):
                    self.tree.delete(item_id)
        self.update_queue_summary()

    def clear_queue(self):
        if self.running:
            return
        if not self.queue_items:
            return
        if not messagebox.askyesno("Wyczysc kolejke", "Usunac wszystkie pozycje z kolejki?"):
            return
        for item_id in list(self.queue_items):
            if self.tree.exists(item_id):
                self.tree.delete(item_id)
        self.queue_items.clear()
        self.update_queue_summary()
        self.progress.set(0)
        self.progress_details.set("Oczekiwanie na pobieranie...")

    def build_command(self, url, settings):
        folder = Path(settings["destination"]).expanduser()

        if settings["quality"] == "1080p lub mniej":
            fmt = "bestvideo[height<=1080]+bestaudio/best[height<=1080]/best"
        elif settings["quality"] == "720p lub mniej":
            fmt = "bestvideo[height<=720]+bestaudio/best[height<=720]/best"
        else:
            fmt = "bestvideo+bestaudio/best"

        file_format = settings["container"].lower()

        # Zachowany dotychczasowy mechanizm yt-dlp.
        return [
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

    def start_queue(self):
        if self.running:
            return

        pending_ids = [
            item_id for item_id, item in self.queue_items.items()
            if item["status"] == "Oczekuje"
        ]
        if not pending_ids:
            messagebox.showinfo("Kolejka", "Brak filmow oczekujacych na pobranie.")
            return

        if not YTDLP or not Path(YTDLP).is_file():
            messagebox.showerror(
                "Brak yt-dlp",
                "Nie znaleziono yt-dlp. Zainstaluj pakiet yt-dlp i uruchom aplikacje ponownie."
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
            messagebox.showerror("Blad folderu", str(error))
            return

        settings = {
            "destination": str(folder),
            "quality": self.quality.get(),
            "container": self.container.get()
        }

        # Migawka ustawien i polecen powstaje w watku GUI.
        # Worker nie odczytuje widgetow Tkinter ani slownika kolejki.
        jobs = []
        for item_id in pending_ids:
            url = self.queue_items[item_id]["url"]
            jobs.append((item_id, url, self.build_command(url, settings)))

        self.stop_event.clear()
        self.running = True
        self.progress.set(0)
        self.progress_details.set("Przygotowanie pierwszego filmu...")
        self.status.set(f"Uruchamianie kolejki: {len(jobs)} filmow.")
        self.start_button.configure(state="disabled")
        self.cancel_button.configure(state="normal")

        self.add_log(f"Rozpoczynam kolejke: {len(jobs)} filmow.")
        self.add_log(f"Format: {settings['container']} | Jakosc: {settings['quality']}")

        self.worker = threading.Thread(
            target=self.queue_worker,
            args=(jobs,),
            daemon=True
        )
        self.worker.start()

    def queue_worker(self, jobs):
        """Worker korzysta tylko z migawki zadan i wysyla zdarzenia do GUI."""
        completed = 0
        failed = 0
        cancelled = 0

        try:
            for index, (item_id, url, command) in enumerate(jobs):
                if self.stop_event.is_set():
                    self.events.put(("item_status", item_id, "Anulowano", "—"))
                    cancelled += 1
                    continue

                self.events.put(("item_status", item_id, "Pobieranie", "0%"))
                self.events.put(("current_item", index + 1, len(jobs), url))

                return_code = None
                process = None

                try:
                    process = subprocess.Popen(
                        command,
                        stdout=subprocess.PIPE,
                        stderr=subprocess.STDOUT,
                        text=True,
                        encoding="utf-8",
                        errors="replace",
                        bufsize=1
                    )

                    with self.process_lock:
                        self.active_process = process
                        if self.stop_event.is_set() and process.poll() is None:
                            try:
                                process.terminate()
                            except OSError:
                                pass

                    for line in process.stdout:
                        line = line.rstrip()
                        if not line:
                            continue

                        self.events.put(("log", line))
                        percent, speed, eta = parse_progress(line)

                        if percent is not None:
                            details = (
                                f"{percent:.1f}%"
                                f" | Predkosc: {speed or '—'}"
                                f" | ETA: {eta or '—'}"
                            )
                            self.events.put(("item_progress", item_id, percent, details))

                    return_code = process.wait()

                except Exception as error:
                    self.events.put(("log", f"Blad uruchomienia pobierania: {error}"))
                    return_code = -1

                finally:
                    with self.process_lock:
                        if self.active_process is process:
                            self.active_process = None

                if self.stop_event.is_set():
                    self.events.put(("item_status", item_id, "Anulowano", "—"))
                    cancelled += 1
                elif return_code == 0:
                    self.events.put(("item_status", item_id, "Zakonczono", "100%"))
                    completed += 1
                else:
                    self.events.put(("item_status", item_id, "Blad", "—"))
                    failed += 1

            # Wszystkie elementy, ktore nie zostaly uruchomione po anulowaniu.
            if self.stop_event.is_set():
                for item_id, _url, _command in jobs:
                    self.events.put(("cancel_if_waiting", item_id))

        finally:
            self.events.put(("queue_finished", completed, failed, cancelled))

    def cancel_queue(self):
        if not self.running:
            return

        self.stop_event.set()
        self.status.set("Anulowanie kolejki...")
        self.progress_details.set("Zatrzymywanie aktywnego pobierania...")

        with self.process_lock:
            process = self.active_process
            if process is not None and process.poll() is None:
                try:
                    process.terminate()
                except OSError:
                    pass

        self.cancel_button.configure(state="disabled")
        self.add_log("Zlecono anulowanie kolejki.")

    def process_events(self):
        try:
            while True:
                event = self.events.get_nowait()
                kind = event[0]

                if kind == "log":
                    self.add_log(event[1])

                elif kind == "item_status":
                    _, item_id, status, progress = event
                    if item_id in self.queue_items:
                        self.queue_items[item_id]["status"] = status
                        self.queue_items[item_id]["progress"] = progress
                        self.update_tree_item(item_id)

                elif kind == "item_progress":
                    _, item_id, percent, details = event
                    if item_id in self.queue_items:
                        self.queue_items[item_id]["progress"] = f"{percent:.1f}%"
                        self.update_tree_item(item_id)
                    self.progress.set(max(0, min(100, percent)))
                    self.progress_details.set(details)

                elif kind == "current_item":
                    _, number, total, url = event
                    self.progress.set(0)
                    self.progress_details.set("0% | Predkosc: — | ETA: —")
                    self.status.set(f"Film {number} z {total}: {url}")

                elif kind == "cancel_if_waiting":
                    item_id = event[1]
                    if item_id in self.queue_items and self.queue_items[item_id]["status"] == "Oczekuje":
                        self.queue_items[item_id]["status"] = "Anulowano"
                        self.queue_items[item_id]["progress"] = "—"
                        self.update_tree_item(item_id)

                elif kind == "queue_finished":
                    _, completed, failed, cancelled = event
                    self.running = False
                    self.start_button.configure(state="normal")
                    self.cancel_button.configure(state="disabled")
                    self.update_queue_summary()

                    if self.closing:
                        self.root.destroy()
                        return

                    if self.stop_event.is_set():
                        self.status.set(
                            f"Kolejka anulowana. Zakonczono: {completed}, bledy: {failed}, anulowano: {cancelled}."
                        )
                        self.progress_details.set("Kolejka zatrzymana.")
                    else:
                        self.status.set(
                            f"Kolejka zakonczona. Sukcesy: {completed}, bledy: {failed}."
                        )
                        self.progress_details.set("Wszystkie zadania z kolejki zostaly przetworzone.")
                    self.add_log(self.status.get())

        except queue.Empty:
            pass

        if self.root.winfo_exists():
            self.root.after(100, self.process_events)

    def close(self):
        if self.running:
            answer = messagebox.askyesno(
                "Zamkniecie programu",
                "Kolejka nadal pracuje. Anulowac pobieranie i zamknac program?"
            )
            if not answer:
                return
            self.closing = True
            self.cancel_queue()
            return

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
