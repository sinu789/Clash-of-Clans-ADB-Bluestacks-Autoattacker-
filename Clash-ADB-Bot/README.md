# Clash of Clans Multi-Instance ADB Bot

This project is an automated farming bot for Clash of Clans, designed to run across multiple Android emulator instances (like BlueStacks) concurrently. It uses ADB (Android Debug Bridge) to interact directly with the emulators in the background, meaning you can use your computer normally while the bots farm!

## How It Works

The core of the bot (`buddy_adb.py`) relies on screen recognition (OpenCV) and ADB commands. 

1.  **Background Operation:** The bot connects to the Android emulator via its local ADB port. It uses `adb shell input tap` to send clicks and `adb exec-out screencap` to take screenshots directly from the emulator's memory. This entirely bypasses the host operating system's mouse and screen, allowing the emulator to be minimized.
2.  **State Machine (Image Recognition):** The bot continuously takes screenshots and uses OpenCV template matching (`cv2.matchTemplate`) against reference images (like the "Attack" button or "End Battle" button). 
    *   **Attack State:** If it sees the "Attack" button on the home screen, it navigates through the matchmaking menus.
    *   **Battle State:** If it detects the "End Battle" button, it knows a match has started. It then executes the deployment sequence.
    *   **Return State:** It waits for the "Return Home" button to appear (or a timeout), and clicks it to complete the cycle.
3.  **Deployment Sequence:** The deployment is hardcoded using X/Y coordinates on the screen. It selects troops (like Valkyries), drops them randomly across predefined coordinates (`DROP_SPOTS`), then deploys heroes and spells.
4.  **Multi-Instance Management:** The `run_all.sh` script iterates through a list of known ADB ports (representing different emulator instances). For each active instance, it opens a new Terminal window and launches a dedicated `buddy_adb.py` process for that specific port.

## Files Included

*   **`buddy_adb.py`**: The primary ADB-based bot script. It takes the ADB port as an argument (e.g., `python3 buddy_adb.py 127.0.0.1:5555`).
*   **`run_all.sh`**: A bash script to easily launch the bot on all your configured BlueStacks instances at once. Edit the `INSTANCES` array in this file to match your emulator ports.
*   **`kill_all.sh`**: A utility script to force quit all running bot instances and close their terminal windows.
*   **`buddy.py`**: A legacy version of the bot that uses `pyautogui` for mouse control. (This version takes over your physical mouse and cannot run in the background).
*   **Image Templates (`*.png`)**: Reference images used for OpenCV template matching (e.g., `Attack.png`, `End.png`, `Return.png`).

## Setup & Requirements

1.  **Python Packages:** You need `opencv-python` (cv2) and `numpy`.
    ```bash
    pip install opencv-python numpy
    ```
2.  **ADB Installed:** You must have ADB installed and accessible in your system's PATH.
3.  **Emulator Setup:**
    *   Enable "Android Debug Bridge" (ADB) in your emulator's settings.
    *   Note the local IP and Port for each instance (usually `127.0.0.1:5555`, `5645`, etc.).
    *   Update the `INSTANCES` array in `run_all.sh` with your ports.
4.  **Screen Coordinates:** The coordinates in `buddy_adb.py` (like `VALKYRIE_COORDS`, `HERO_SLOTS`, `DROP_SPOTS`) are hardcoded. If your emulator resolution or UI scale differs, you will need to update these coordinates using the "Show pointer location" developer tool in Android.

## Usage

**To start all instances:**
```bash
./run_all.sh
```

**To stop all instances:**
```bash
./kill_all.sh
```

**To run a single instance manually:**
```bash
python3 buddy_adb.py 127.0.0.1:5555
```
