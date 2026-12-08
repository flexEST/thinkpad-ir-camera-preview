# ThinkPad IR Camera Preview

A small Python viewer for a Windows Hello-compatible infrared webcam, adapted from a ThinkPad T470 prototype. It opens a visible, local grayscale preview and releases the camera when you leave. It does not record or save frames, upload images, recognize faces, or sign anyone in. Near-infrared video is not thermal imaging.

## Run on Windows

You need Windows 10 (1809 or later) or Windows 11, a compatible IR camera with its driver installed, and a Python environment that supports the dependencies. If Windows blocks camera access, check its camera privacy settings and allow access for desktop apps. Some T470 configurations only have an ordinary RGB camera.

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe preview.py
```

Press **Esc** in the preview or close the window to quit. If automatic selection opens the wrong device, use `--group 1` (or another index for your PC). For example:

```powershell
.\.venv\Scripts\python.exe preview.py --group 1
```

If you don't know the index, the upstream `.\.venv\Scripts\whircam.exe --list` command lists IR-capable camera groups. Group numbers vary by device. The viewer uses the [whircam Python API](https://pypi.org/project/whircam/0.1.0/).

## Tests

Run `python -m unittest -v` without a camera or third-party packages. These tests exercise selection, frame display, exit, and cleanup through fake camera and display objects; they do not test drivers or a real sensor.
