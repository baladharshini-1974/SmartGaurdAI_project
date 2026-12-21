# SmartGuardAI

A Python-based real-time camera monitoring project that detects and
tracks people, monitors a user-defined virtual boundary, and records
possible intrusion events.

> **Project status:** This is a prototype. Detection and
> boundary-crossing results depend on camera quality, lighting, model
> performance, and tracking stability. Test it in a controlled
> environment before relying on it.

## Features

-   Reads video from a laptop camera or a compatible CCTV/IP camera
    stream.
-   Uses **RT-DETR** for person detection.
-   Uses **ByteTrack** through Ultralytics to assign temporary tracking
    IDs.
-   Lets the operator draw a virtual line on the camera window.
-   Lets the operator switch which side of the line is treated as
    restricted.
-   Displays person bounding boxes and status labels.
-   Plays a software buzzer while the application considers one or more
    tracked people to be intruders.
-   Saves event screenshots and appends event details to a CSV file.

## How it works

1.  The application opens the configured camera source.
2.  RT-DETR detects people in each frame.
3.  ByteTrack attempts to maintain a tracking ID for each detected
    person.
4.  The operator draws a virtual line on the camera view and selects the
    restricted side.
5.  The application checks tracked people against the virtual line and
    restricted side.
6.  When its current logic identifies a possible intrusion, it can
    activate the alarm and record an event.

**Important terminology:** "Intruder" is a project-defined status
meaning that the software considers a tracked person to be in the
configured restricted area. The system does not identify a person's
real-world identity or determine whether they are authorized.

## Project structure

``` text
SmartGaurdAI/
├── alarm.py
├── camera.py
├── config.py
├── detector.py
├── line.py
├── logger.py
├── main.py
├── requirements.txt
├── tracker.py
├── rtdetr-l.pt
└── events/
    ├── events.csv
    └── screenshots/
```

The `events/` folder and its contents are created automatically when the
application runs and records events. The `models/` folder, if present,
is currently unused. The `detector.py` module is present, but the
current `main.py` uses `PersonTracker` from `tracker.py`, which loads
the RT-DETR model itself.

## Requirements

-   Windows, macOS, or Linux
-   Python installed
-   A working camera, or a compatible CCTV/IP camera stream
-   Internet access may be needed when installing Python packages for
    the first time

The project has been tested in the described development environment
with Python 3.14.7. Package compatibility can vary by operating system
and Python version.

## Installation (Windows / VS Code)

1.  Open the project folder in Visual Studio Code.

2.  Open **Terminal → New Terminal**.

3.  Change to the project directory if the terminal is not already
    there:

    ``` powershell
    cd "C:\Users\KiTE\Downloads\SmartGaurdAI"
    ```

4.  (Recommended) Create a virtual environment:

    ``` powershell
    python -m venv .venv
    ```

5.  Activate it:

    ``` powershell
    .\.venv\Scripts\Activate.ps1
    ```

    If PowerShell blocks activation, use Command Prompt and run:

    ``` bat
    .venv\Scripts\activate.bat
    ```

6.  Install the packages:

    ``` powershell
    python -m pip install --upgrade pip
    pip install -r requirements.txt
    ```

7.  ByteTrack may require the `lap` package in the environment. If the
    tracker reports that `lap` is missing, install it:

    ``` powershell
    pip install lap
    ```

8.  Make sure the model weights file `rtdetr-l.pt` is in the project
    root, next to `main.py`.

## Configuration

Open `config.py` to configure the camera and application settings.

``` python
CAMERA_SOURCE = 0
MODEL_PATH = "rtdetr-l.pt"
CONFIDENCE = 0.40
```

-   `CAMERA_SOURCE = 0` uses the default laptop webcam in the usual
    setup.
-   For a supported CCTV/IP camera, replace `0` with the stream URL
    supplied by the camera/NVR administrator. Stream compatibility
    depends on the camera and OpenCV build.
-   `MODEL_PATH` is the path to the RT-DETR weights file.
-   `CONFIDENCE` is the minimum detection confidence threshold.

Keep camera credentials private. Do not commit stream URLs containing
usernames or passwords to a public repository.

## Run the application

From the project root, run:

``` powershell
python main.py
```

Wait for the model to load and the camera window to appear.

## Controls

  Control                    Action
  -------------------------- -------------------------------------------------
  Left mouse button + drag   Draw the virtual boundary line
  `S`                        Switch the restricted side of the line
  `R`                        Clear the current line so it can be drawn again
  `Q`                        Quit the application

Draw a line with a visible length. Use `S` to change which side is
considered restricted.

## Event records

When the application records an event, it saves:

-   A screenshot under `events/screenshots/`
-   A row in `events/events.csv`

The CSV currently contains these columns:

  Column         Meaning
  -------------- ----------------------------------------
  `Date`         Event date
  `Time`         Event time
  `Person_ID`    Temporary tracker ID
  `Event`        Event label (currently `LINE_CROSSED`)
  `Screenshot`   Screenshot filename

The CSV and screenshot folder are created automatically. Tracker IDs are
temporary and should not be treated as a person's identity or as a
permanent identifier across separate runs.

## Troubleshooting

### Camera does not open

-   Check that the camera is connected and not being used exclusively by
    another application.
-   Check `CAMERA_SOURCE` in `config.py`.
-   For an IP camera, confirm the stream URL and that the camera/NVR
    permits access from this computer.

### Model file error

-   Confirm that `rtdetr-l.pt` exists in the project root.
-   Confirm that `MODEL_PATH` in `config.py` matches the filename and
    location.

### Missing package error

Run:

``` powershell
pip install -r requirements.txt
```

If the error specifically says `lap` is missing, run:

``` powershell
pip install lap
```

### No alarm sound

-   Check the computer's volume and audio output device.
-   Confirm that the audio device is available to Pygame.
-   Check the terminal for audio initialization errors.

### Tracking IDs change or become `-1`

Tracking IDs can be temporary or unavailable when tracking is uncertain.
The current application ignores `-1` when adding an intrusion event, but
tracking can still be imperfect.

## Current limitations

-   The current boundary logic is a prototype and does not reliably
    establish every person's movement history across the line. A
    bounding-box intersection in a frame is not the same as a robust,
    confirmed side-to-side transition.
-   Person tracking can lose or change IDs, especially with occlusion,
    crowded scenes, or poor video.
-   The event log records the event time; it does not currently
    calculate how long a person stayed in the restricted area.
-   The current system does not recognize faces, verify authorization,
    or identify people.
-   The current interface is a camera window with status text, not a
    separate web-based dashboard.
-   A software buzzer is not a physical siren or a replacement for a
    professionally installed security system.

## Safety and privacy

Use the system only with appropriate permission to access the camera and
monitor the location. Inform relevant people when required by local
rules and organizational policy. Store recordings and logs securely,
limit access, and define an appropriate retention period.

## Technologies

-   Python
-   OpenCV
-   Ultralytics RT-DETR
-   ByteTrack
-   Pygame
-   NumPy

## License

No license has been specified for this project yet. Add a `LICENSE` file
before distributing or publishing the project if you want to define
reuse permissions.
