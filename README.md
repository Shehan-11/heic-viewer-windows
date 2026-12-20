# HEIC Viewer & Converter for Windows

A small, free, open-source app for viewing iPhone **.heic / .heif** photos on Windows and converting them to **JPG** or **PNG**. It doesn't need Microsoft's paid HEVC extension.

![Screenshot](screenshot.png)

## Features

- View HEIC/HEIF photos. The preview resizes with the window, and the ← / → arrow keys move between photos.
- Open single files, several files or a whole folder.
- Convert the selected photos, or all of them, to **JPG** (quality 10–100) or **PNG**.
- Photos are turned the right way up using their EXIF orientation.
- Photo details (date, camera, GPS) are copied into the converted files.
- Existing files are never overwritten: a new copy is saved as `photo (1).jpg`.
- Conversion runs in the background, with a progress bar.

## Download (no install needed)

1. Go to the [**latest release**](https://github.com/Shehan-11/heic-viewer-windows/releases/latest) and download **`HEICViewer.exe`**.
2. Double-click it. It doesn't need installing or Python.

> Windows SmartScreen may warn you because the .exe isn't code-signed. Click **More info → Run anyway**.
> If you'd rather not trust a downloaded .exe, run the app from source (below) or build the .exe yourself.

## Run from source

Requirements:

- Windows 10 or 11
- [Python 3.9+](https://www.python.org/downloads/). When you install it, tick **"Add Python to PATH"**.

Steps:

1. Download this repository: **Code → Download ZIP**, then extract it. Or clone it:
   ```powershell
   git clone https://github.com/Shehan-11/heic-viewer-windows.git
   ```
2. Double-click **`run.bat`**.
   The first time, it installs the required libraries (`pillow`, `pillow-heif`) and then opens the app.

To install and run it by hand instead:

```powershell
python -m pip install -r requirements.txt
python heic_viewer.py
```

You can also pass files on the command line:

```powershell
python heic_viewer.py photo1.heic photo2.heic
```

## Build the .exe yourself

Double-click **`build_exe.bat`**. It installs [PyInstaller](https://pyinstaller.org/) and creates `dist\HEICViewer.exe`.

## Keyboard shortcuts

| Key | Action |
| --- | --- |
| Ctrl+O | Open files |
| ← / → | Previous / next photo |
| Delete | Remove the selected photos from the list |

## How it works

The app uses [Tkinter](https://docs.python.org/3/library/tkinter.html) for the window, [Pillow](https://python-pillow.org/) for working with images and [pillow-heif](https://github.com/bigcat88/pillow_heif) (built on libheif) to decode HEIC files.

## Contributing

Issues and pull requests are welcome.

## License

[MIT](LICENSE)
