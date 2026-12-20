"""HEIC Viewer & Converter - view .heic/.heif photos and convert them to JPG or PNG."""

import os
import sys
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from PIL import Image, ImageOps, ImageTk
from pillow_heif import register_heif_opener

register_heif_opener()

HEIC_TYPES = [("HEIC/HEIF images", "*.heic *.heif *.HEIC *.HEIF"), ("All files", "*.*")]


def convert_file(src, out_dir, fmt, quality):
    """Convert one HEIC file. Returns the output path."""
    with Image.open(src) as img:
        img = ImageOps.exif_transpose(img)
        exif = img.info.get("exif")
        base = os.path.splitext(os.path.basename(src))[0]
        ext = ".jpg" if fmt == "JPG" else ".png"
        dst = os.path.join(out_dir, base + ext)
        n = 1
        while os.path.exists(dst):
            dst = os.path.join(out_dir, f"{base} ({n}){ext}")
            n += 1
        if fmt == "JPG":
            if img.mode not in ("RGB", "L"):
                img = img.convert("RGB")
            kwargs = {"quality": quality, "optimize": True}
            if exif:
                kwargs["exif"] = exif
            img.save(dst, "JPEG", **kwargs)
        else:
            kwargs = {"optimize": True}
            if exif:
                kwargs["exif"] = exif
            img.save(dst, "PNG", **kwargs)
    return dst


class App(tk.Tk):
    def __init__(self, initial_files=()):
        super().__init__()
        self.title("HEIC Viewer & Converter")
        self.geometry("1100x700")
        self.minsize(700, 450)

        self.files = []
        self.current_img = None
        self.photo = None
        self._resize_job = None

        self._set_icon()
        self._build_ui()
        self.add_files(initial_files)

    def _set_icon(self):
        base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
        icon = os.path.join(base, "assets", "icon.ico")
        if os.path.exists(icon):
            try:
                self.iconbitmap(icon)
            except tk.TclError:
                pass

    # ---------- UI ----------
    def _build_ui(self):
        toolbar = ttk.Frame(self, padding=6)
        toolbar.pack(side=tk.TOP, fill=tk.X)

        ttk.Button(toolbar, text="Open files…", command=self.open_files).pack(side=tk.LEFT)
        ttk.Button(toolbar, text="Open folder…", command=self.open_folder).pack(side=tk.LEFT, padx=4)
        ttk.Button(toolbar, text="Remove", command=self.remove_selected).pack(side=tk.LEFT)
        ttk.Button(toolbar, text="Clear", command=self.clear_files).pack(side=tk.LEFT, padx=4)

        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=8)

        ttk.Label(toolbar, text="Format:").pack(side=tk.LEFT)
        self.fmt = tk.StringVar(value="JPG")
        ttk.Radiobutton(toolbar, text="JPG", variable=self.fmt, value="JPG",
                        command=self._toggle_quality).pack(side=tk.LEFT)
        ttk.Radiobutton(toolbar, text="PNG", variable=self.fmt, value="PNG",
                        command=self._toggle_quality).pack(side=tk.LEFT)

        ttk.Label(toolbar, text="  Quality:").pack(side=tk.LEFT)
        self.quality = tk.IntVar(value=92)
        self.quality_spin = ttk.Spinbox(toolbar, from_=10, to=100, width=5, textvariable=self.quality)
        self.quality_spin.pack(side=tk.LEFT)

        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=8)

        ttk.Button(toolbar, text="Convert selected", command=lambda: self.convert(False)).pack(side=tk.LEFT)
        ttk.Button(toolbar, text="Convert all", command=lambda: self.convert(True)).pack(side=tk.LEFT, padx=4)

        paned = ttk.PanedWindow(self, orient=tk.HORIZONTAL)
        paned.pack(fill=tk.BOTH, expand=True)

        left = ttk.Frame(paned, padding=(6, 0, 0, 6))
        self.listbox = tk.Listbox(left, selectmode=tk.EXTENDED, activestyle="none", width=32)
        sb = ttk.Scrollbar(left, orient=tk.VERTICAL, command=self.listbox.yview)
        self.listbox.configure(yscrollcommand=sb.set)
        self.listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        sb.pack(side=tk.LEFT, fill=tk.Y)
        self.listbox.bind("<<ListboxSelect>>", self.on_select)
        paned.add(left, weight=1)

        self.canvas = tk.Canvas(paned, bg="#202124", highlightthickness=0)
        self.canvas.bind("<Configure>", self._on_canvas_resize)
        paned.add(self.canvas, weight=4)

        bottom = ttk.Frame(self, padding=(6, 2))
        bottom.pack(side=tk.BOTTOM, fill=tk.X)
        self.status = tk.StringVar(value="Open some .heic files to begin.")
        ttk.Label(bottom, textvariable=self.status).pack(side=tk.LEFT)
        self.progress = ttk.Progressbar(bottom, length=200, mode="determinate")
        self.progress.pack(side=tk.RIGHT)

        self.bind("<Left>", lambda e: self._step(-1))
        self.bind("<Right>", lambda e: self._step(1))
        self.bind("<Delete>", lambda e: self.remove_selected())
        self.bind("<Control-o>", lambda e: self.open_files())

        self._draw_placeholder()

    def _toggle_quality(self):
        self.quality_spin.configure(state="normal" if self.fmt.get() == "JPG" else "disabled")

    # ---------- File list ----------
    def open_files(self):
        paths = filedialog.askopenfilenames(title="Open HEIC photos", filetypes=HEIC_TYPES)
        self.add_files(paths)

    def open_folder(self):
        folder = filedialog.askdirectory(title="Open folder with HEIC photos")
        if folder:
            paths = sorted(
                os.path.join(folder, f) for f in os.listdir(folder)
                if f.lower().endswith((".heic", ".heif"))
            )
            if not paths:
                messagebox.showinfo("No photos", "No .heic or .heif files were found in that folder.")
            self.add_files(paths)

    def add_files(self, paths):
        added = 0
        for p in paths:
            p = os.path.abspath(p)
            if p not in self.files and os.path.isfile(p):
                self.files.append(p)
                self.listbox.insert(tk.END, os.path.basename(p))
                added += 1
        if added:
            self.status.set(f"{len(self.files)} file(s) loaded.")
            if not self.listbox.curselection():
                idx = len(self.files) - added
                self.listbox.selection_set(idx)
                self.listbox.see(idx)
                self.on_select()

    def remove_selected(self):
        for i in reversed(self.listbox.curselection()):
            self.listbox.delete(i)
            del self.files[i]
        self.current_img = None
        self._draw_placeholder()
        self.status.set(f"{len(self.files)} file(s) loaded.")

    def clear_files(self):
        self.listbox.delete(0, tk.END)
        self.files.clear()
        self.current_img = None
        self._draw_placeholder()
        self.status.set("Open some .heic files to begin.")

    def _step(self, delta):
        if not self.files:
            return
        sel = self.listbox.curselection()
        i = (sel[0] if sel else 0) + delta
        i = max(0, min(len(self.files) - 1, i))
        self.listbox.selection_clear(0, tk.END)
        self.listbox.selection_set(i)
        self.listbox.see(i)
        self.on_select()

    # ---------- Preview ----------
    def on_select(self, _event=None):
        sel = self.listbox.curselection()
        if not sel:
            return
        path = self.files[sel[0]]
        try:
            with Image.open(path) as img:
                img = ImageOps.exif_transpose(img)
                img.load()
                self.current_img = img.copy()
            w, h = self.current_img.size
            size_mb = os.path.getsize(path) / 1_048_576
            self.status.set(f"{os.path.basename(path)}  —  {w}×{h}px, {size_mb:.1f} MB")
        except Exception as e:
            self.current_img = None
            self.status.set(f"Could not open {os.path.basename(path)}: {e}")
        self._render()

    def _on_canvas_resize(self, _event):
        if self._resize_job:
            self.after_cancel(self._resize_job)
        self._resize_job = self.after(80, self._render)

    def _render(self):
        if self.current_img is None:
            self._draw_placeholder()
            return
        cw, ch = self.canvas.winfo_width(), self.canvas.winfo_height()
        if cw < 40 or ch < 40:  # not laid out yet; <Configure> will re-render
            return
        img = self.current_img.copy()
        img.thumbnail((cw - 20, ch - 20), Image.LANCZOS)
        self.photo = ImageTk.PhotoImage(img)
        self.canvas.delete("all")
        self.canvas.create_image(cw // 2, ch // 2, image=self.photo, anchor=tk.CENTER)

    def _draw_placeholder(self):
        self.canvas.delete("all")
        cw, ch = self.canvas.winfo_width(), self.canvas.winfo_height()
        self.canvas.create_text(cw // 2, ch // 2, fill="#9aa0a6", font=("Segoe UI", 13),
                                text="No photo selected\n\nUse “Open files…” (Ctrl+O)", justify=tk.CENTER)

    # ---------- Conversion ----------
    def convert(self, all_files):
        if all_files:
            targets = list(self.files)
        else:
            targets = [self.files[i] for i in self.listbox.curselection()]
        if not targets:
            messagebox.showinfo("Nothing to convert", "Open or select at least one HEIC file first.")
            return
        out_dir = filedialog.askdirectory(title="Choose where to save converted files",
                                          initialdir=os.path.dirname(targets[0]))
        if not out_dir:
            return
        fmt = self.fmt.get()
        try:
            quality = max(10, min(100, int(self.quality.get())))
        except (tk.TclError, ValueError):
            quality = 92
        self.progress.configure(maximum=len(targets), value=0)
        threading.Thread(target=self._convert_worker, args=(targets, out_dir, fmt, quality),
                         daemon=True).start()

    def _convert_worker(self, targets, out_dir, fmt, quality):
        errors = []
        for n, src in enumerate(targets, 1):
            self.after(0, self.status.set, f"Converting {n}/{len(targets)}: {os.path.basename(src)}")
            try:
                convert_file(src, out_dir, fmt, quality)
            except Exception as e:
                errors.append(f"{os.path.basename(src)}: {e}")
            self.after(0, self.progress.configure, {"value": n})
        self.after(0, self._convert_done, len(targets), errors, out_dir, fmt)

    def _convert_done(self, total, errors, out_dir, fmt):
        ok = total - len(errors)
        self.status.set(f"Converted {ok}/{total} file(s) to {fmt} in {out_dir}")
        if errors:
            messagebox.showwarning("Some files failed", "\n".join(errors[:15]))
        elif messagebox.askyesno("Done", f"Converted {ok} file(s) to {fmt}.\n\nOpen the output folder?"):
            os.startfile(out_dir)


if __name__ == "__main__":
    App(sys.argv[1:]).mainloop()
