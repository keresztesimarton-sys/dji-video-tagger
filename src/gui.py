import logging
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox
from typing import Optional

import customtkinter as ctk

from src.extractor import extract_geotagged_frames

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

FREQ_OPTIONS = {
    "2 frames / sec (500 ms)": 500,
    "1 frame / sec (1000 ms)": 1000,
    "1 frame / 2 sec (2000 ms)": 2000,
}


class DroneGeotaggerApp(ctk.CTk):
    def __init__(self) -> None:
        super().__init__()

        self.title("DJI Video Geotagger")
        self.geometry("500x420")
        self.video_path: Optional[Path] = None

        self.label_title = ctk.CTkLabel(
            self, text="DJI Video to Geotagged Frames", font=ctk.CTkFont(size=20, weight="bold")
        )
        self.label_title.pack(pady=(20, 10))

        self.btn_select = ctk.CTkButton(
            self, text="1. Select Video (.MP4)", command=self.select_file, height=40
        )
        self.btn_select.pack(pady=10)

        self.label_file = ctk.CTkLabel(self, text="No file selected.", text_color="gray")
        self.label_file.pack(pady=(0, 10))

        self.label_freq = ctk.CTkLabel(self, text="Extraction interval:")
        self.label_freq.pack(pady=(10, 0))

        self.freq_var = tk.StringVar(value="1 frame / sec (1000 ms)")
        self.dropdown_freq = ctk.CTkOptionMenu(
            self, variable=self.freq_var, values=list(FREQ_OPTIONS.keys())
        )
        self.dropdown_freq.pack(pady=5)

        self.btn_start = ctk.CTkButton(
            self,
            text="2. Start Extraction",
            command=self.start_processing,
            height=40,
            fg_color="green",
            hover_color="darkgreen",
        )
        self.btn_start.pack(pady=20)

        self.progress = ctk.CTkProgressBar(self, width=400)
        self.progress.pack(pady=10)
        self.progress.set(0)

        self.label_status = ctk.CTkLabel(self, text="Idle...", font=ctk.CTkFont(size=14))
        self.label_status.pack(pady=5)

    def select_file(self) -> None:
        filepath = filedialog.askopenfilename(
            title="Select DJI Video", filetypes=[("MP4 Videos", "*.mp4 *.MP4")]
        )
        if filepath:
            self.video_path = Path(filepath)
            self.label_file.configure(text=self.video_path.name, text_color="white")
            self.progress.set(0)
            self.label_status.configure(text="File loaded. Ready to start.", text_color="white")

    def start_processing(self) -> None:
        if not self.video_path:
            messagebox.showwarning("Warning", "Please select a video file first.")
            return

        self._set_controls_state("disabled")
        self.progress.set(0)
        self._set_status("Starting extraction...", "yellow")

        step_ms = FREQ_OPTIONS[self.freq_var.get()]
        threading.Thread(
            target=self._run_extraction, args=(self.video_path, step_ms), daemon=True
        ).start()

    def _run_extraction(self, video_path: Path, step_ms: int) -> None:
        def on_progress(current: int, total: int) -> None:
            self.after(0, self._update_progress, current, total)

        try:
            saved_count, output_dir = extract_geotagged_frames(
                video_path=video_path, step_ms=step_ms, progress_callback=on_progress
            )
            self.after(0, self._on_success, saved_count, output_dir)
        except Exception as exc:
            self.after(0, self._on_error, str(exc))
        finally:
            self.after(0, self._set_controls_state, "normal")

    def _update_progress(self, current: int, total: int) -> None:
        self.progress.set(current / total)
        self._set_status(f"Processing: {current} / {total} frames...", "white")

    def _on_success(self, saved_count: int, output_dir: Path) -> None:
        self._set_status(f"Done. Saved {saved_count} frames.", "green")
        messagebox.showinfo("Completed", f"Saved {saved_count} geotagged frames to:\n{output_dir}")

    def _on_error(self, error_message: str) -> None:
        self._set_status(f"Error: {error_message}", "red")
        messagebox.showerror("Error", error_message)

    def _set_status(self, text: str, color: str) -> None:
        self.label_status.configure(text=text, text_color=color)

    def _set_controls_state(self, state: str) -> None:
        self.btn_select.configure(state=state)
        self.btn_start.configure(state=state)
        self.dropdown_freq.configure(state=state)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    app = DroneGeotaggerApp()
    app.mainloop()
