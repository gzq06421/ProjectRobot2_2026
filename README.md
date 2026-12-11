# Project Robot2: Using Agile with micro:bit Robot - Face Recognition

Project Semester 5 coursework.  The project extends the micro:bit robot from
Project 4 with three functions:

1. Display numbers 1, 2 and 3 on the micro:bit 5x5 LED matrix.
2. Recognise three enrolled faces and map each face to a number on the LED matrix.
3. Protect recognised face data with a salted SHA-256 hash.

The work follows a three-sprint Scrum process.  The Product Owner, Scrum Master
and Developer role branches are kept in this repository and merged into `main`
for the final release.  See `docs/agile/` for the backlog, sprint plan and
review records, and `docs/Agile_Sprint_Backlog_and_Burndown.xlsx` for the
burndown charts.

## Repository structure

```
code/microbit/     micro:bit MicroPython display and UART receiver
code/k210/         instructions for the course K210 face-recognition program
code/pc/           OpenCV testbed and the salted SHA-256 utility
code/tests/        hash unit tests
docs/              reports, presentation, video script and Agile artefacts
portfolio/         online CV / digital portfolio source
assets/            diagrams and placeholder photos
video/             video link and recording notes
```

## Hardware

- micro:bit v2 robot kit (Tiny:bit Pro course kit)
- K210 AI vision module, camera and TF card with the course face models
- battery pack approved for the kit
- laptop with webcam (for the optional PC testbed)

## Quick start

```bash
cd code/pc
python -m pip install -r requirements.txt
python download_models.py
python face_recognition_demo.py enroll --names "Face 1,Face 2,Face 3"
python face_recognition_demo.py run --threshold 0.40
python protect_face_data.py --labels "1=Face 1,2=Face 2,3=Face 3" --out face_hashes.json
```

The micro:bit program is `code/microbit/microbit_display.py`.  The K210
program is the course TF-card file described in `code/k210/README.md`.

## Links

- GitHub repository: <https://github.com/[username]/ProjectRobot2_2026>
- Demo video: <[Bilibili video URL]>
- Portfolio: <https://[username].github.io/ProjectRobot2_2026/portfolio/>

Replace the bracketed placeholders before submission.

## Licence

The student code is released under the MIT licence.  Third-party components
(OpenCV, OpenCV Zoo models, micro:bit MicroPython, MaixPy/K210, the Yahboom
course kit) remain under their own licences.  See `docs/` for attributions.
