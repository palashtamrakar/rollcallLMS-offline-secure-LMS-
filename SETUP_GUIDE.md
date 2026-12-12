# Roll Call LMS — Fresh Laptop Setup Guide

Use this guide to set up Roll Call on a laptop that does not already have Python installed. The application runs on the laptop, while the database and uploaded lesson files stay on the pendrive in `pendriveData/`.

## What you need

- The Roll Call project folder, obtained from a trusted source and extracted onto the laptop.
- A writable USB pendrive with enough free space for the database, videos, and presentations.
- If you will move the pendrive between Windows and macOS, exFAT is a suitable file system; formatting erases the drive, so back up existing files first.
- Internet access for the initial Python and package installation. After setup, the LMS runs locally; online video links still need internet.
- Permission to install Python on the laptop. Ask its owner or administrator first if required.

No separate database server or web server needs to be installed. The launcher starts the local server and opens the LMS in a browser.

## 1. Prepare the pendrive

The storage folder must be named exactly `pendriveData` and placed at the root of the pendrive. The project includes a starter `pendriveData/` folder containing the required hidden `.rollcall-storage` marker.

### For a brand-new pendrive data folder

Do this once, and only if the pendrive does not already contain Roll Call data. Replace the example drive path with the actual USB volume path. Copy the project’s `pendriveData` folder to the pendrive root, then create an empty database file and the required upload folders.

**Windows PowerShell** (example drive `E:`; run from the project folder):

```powershell
$drive = "E:"
Copy-Item -Recurse .\pendriveData "$drive\pendriveData"
New-Item -ItemType File -Path "$drive\pendriveData\roll_call.db"
New-Item -ItemType Directory -Force -Path "$drive\pendriveData\uploads\videos", "$drive\pendriveData\uploads\presentations"
```

**macOS Terminal** (replace `YourUSB` with the mounted volume name; run from the project folder):

```bash
USB="/Volumes/YourUSB"
cp -R pendriveData "$USB/pendriveData"
touch "$USB/pendriveData/roll_call.db"
mkdir -p "$USB/pendriveData/uploads/videos" "$USB/pendriveData/uploads/presentations"
```

**Linux Terminal** (replace the example path with the actual mounted volume path; run from the project folder):

```bash
USB="/media/$USER/YourUSB"
cp -R pendriveData "$USB/pendriveData"
touch "$USB/pendriveData/roll_call.db"
mkdir -p "$USB/pendriveData/uploads/videos" "$USB/pendriveData/uploads/presentations"
```

If the pendrive already has Roll Call data, do **not** copy the starter folder over it or create a new database. Keep its existing `pendriveData/` folder intact. The launcher requires exactly one connected volume with a valid Roll Call marker and data folder.

## 2. Install Python

Install Python 3.11 or newer from an official source. Do not download Python installers from third-party sites.

- **Windows:** Install Python 3.13 for the current user from [python.org/downloads/windows](https://www.python.org/downloads/windows/), using the default location `%LocalAppData%\Programs\Python\Python313\python.exe`. The Windows launcher expects Python 3.13 at this location unless `backend\.venv` has already been created. Do not download Python installers from third-party sites.
- **macOS:** Download the macOS installer from [python.org/downloads/macos](https://www.python.org/downloads/macos/). Complete the installer, then use `python3` in Terminal.
- **Linux:** Install Python 3, `pip`, and the venv package using the distribution’s package manager. On Ubuntu/Debian, for example:

  ```bash
  sudo apt update
  sudo apt install python3 python3-venv python3-pip
  ```

Open a new terminal after installing and check that Python is available:

**Windows PowerShell:**

```powershell
& "$env:LocalAppData\Programs\Python\Python313\python.exe" --version
```

**macOS/Linux Terminal:**

```bash
python3 --version
```

The version shown should be 3.11 or newer. If the command is not found, restart the terminal; on Windows, rerun the installer and confirm Python 3.13 was installed to the location above.
Some Linux distributions provide an older system `python3` by default. Install a supported newer Python through the distribution’s package manager and use its versioned command (for example, `python3.11`) in the version check and virtual-environment commands below. Do not replace the operating system’s system Python.

## 3. Install the LMS packages

Open PowerShell or Terminal and change directory to the extracted project folder. Use the full path if needed, for example `cd "C:\Users\Name\Desktop\roll-call-lms_onprem"` on Windows or `cd "$HOME/Desktop/roll-call-lms_onprem"` on macOS/Linux.

Create a virtual environment inside the project and install its dependencies. The virtual environment keeps the LMS packages separate from the laptop’s other Python software.

**Windows PowerShell:**

```powershell
& "$env:LocalAppData\Programs\Python\Python313\python.exe" -m venv backend\.venv
backend\.venv\Scripts\python.exe -m pip install --upgrade pip
backend\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
```

**macOS/Linux Terminal:**

```bash
python3 -m venv backend/.venv
backend/.venv/bin/python -m pip install --upgrade pip
backend/.venv/bin/python -m pip install -r backend/requirements.txt
```

Wait for the install command to finish successfully. Keep the project’s `backend/.venv` on that laptop; virtual environments are specific to the operating system and should not be copied between laptops.

## 4. Start Roll Call

Connect the pendrive before starting the application. Start the launcher from the project folder:

- **Windows:** Double-click `start.bat`, or run `start.bat` in PowerShell.
- **macOS:** In Terminal, run `bash ./start.command`.
- **Linux:** In Terminal, run `bash ./start.sh`.

The launcher searches mounted drives for the marked `pendriveData` folder. If it says it is waiting, connect the pendrive and allow a few seconds for the next check. Leave only the intended Roll Call pendrive connected if more than one matching data folder is detected. Do not start Uvicorn directly; that skips the pendrive discovery and validation step.

When startup succeeds, the browser should open automatically. If it does not, open [http://127.0.0.1:8000](http://127.0.0.1:8000). The server binds to this laptop only; it is not exposed to other computers on the network.

## 5. Confirm it is working

- The application page loads at `http://127.0.0.1:8000`.
- The API health check responds at `http://127.0.0.1:8000/health` with a status of `ok`.
- After the first successful start, `roll_call.db` should contain the LMS database tables on the pendrive.

Course CRUD, student/teacher records, and uploaded files are persisted on the pendrive. Module media is organized under `pendriveData/subjects/<subject>/levels/<level>/modules/`. Browser persona selection is temporary and is not saved as local browser identity data.

## Stop and protect the data

Stop the server with `Ctrl+C` in its terminal window (or close the launcher window), wait for it to exit, then eject the pendrive using the operating system’s safe-eject option. Do not unplug the drive while the LMS is running. Back up the entire `pendriveData/` folder while the application is stopped. The pendrive is not encrypted, so anyone with access to it may be able to read its contents.

## Troubleshooting

- **Python command not found:** Reopen the terminal after installation. On Windows, confirm Python 3.13 exists at `%LocalAppData%\Programs\Python\Python313\python.exe`.
- **`No module named ...` or `No module named uvicorn`:** Re-run the dependency installation command in step 3 from the project folder, using the Python executable inside `backend/.venv`.
- **Launcher keeps waiting for the pendrive:** Check that the volume is mounted, the folder is exactly `pendriveData` at its root, and it contains `.rollcall-storage`, `roll_call.db`, `uploads/videos/`, and `uploads/presentations/`.
- **More than one storage folder found:** Eject any other volume containing a marked `pendriveData` folder and restart.
- **Port 8000 is already in use:** Stop the other local service using that port, then start Roll Call again.
- **PowerPoint or video upload fails:** Check that the pendrive has free space and is writable, and try a supported file format shown in the LMS.