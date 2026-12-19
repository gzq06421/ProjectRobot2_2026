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
code/microbit/     micro:bit Task 1 display and Task 2 face receiver
code/k210/         K210 Task 2 face-recognition program and model notes
code/pc/           OpenCV testbed and the salted SHA-256 utility
code/tests/        hash unit tests
docs/              reports, presentation, video script and Agile artefacts
portfolio/         online CV / digital portfolio source
assets/            diagrams and placeholder photos
video/             video link and recording notes
```

## Roles

This is an individual coursework submission. The author acted as Product Owner, Scrum Master
and Developer, with one Git branch per role. The robot kit and the course demonstration were
used for the project. The Task 2 K210/micro:bit programs follow the course demonstration;
attribution is recorded in `THIRD_PARTY_NOTICES.md`.

## Deliverables

- Technical Report: `docs/Tech_Report_ProjectRobot2.pdf` (editable source: `.docx`)
- Socio-Technical Analysis Report: `docs/Socio-Technical_Analysis_Report.pdf`
- Career Development Plan: `docs/Career_Development_Plan.pdf`
- Presentation: `docs/ProjectRobot2_Presentation.pptx` (PDF preview also included)
- Video script and shot list: `docs/Video_Script_and_Shot_List.pdf`
- Agile workbook: `docs/Agile_Sprint_Backlog_and_Burndown.xlsx`
- Combined report package: `docs/Combined_Reports.pdf`
- Online CV and portfolio: `portfolio/index.html`
- Demo video: `video/README.md`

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

The Task 1 micro:bit program is `code/microbit/microbit_display.py`.  The Task 2
K210 program is `code/k210/k210_face.py` (follows the course demonstration; see
`THIRD_PARTY_NOTICES.md`).  Copy it to the TF card
root as `main.py`; the three vendor `.kmodel` files listed in
`code/k210/README.md` must be on the card.  The Task 2 micro:bit receiver is
`code/microbit/microbit_face.py`; flash it for the face-recognition demo.  The
vendor `.kmodel` files are not committed.

## Credits

The Task 2 K210/micro:bit face-recognition programs (`code/k210/k210_face.py` and
`code/microbit/microbit_face.py`) follow the course demonstration; attribution is
recorded in `THIRD_PARTY_NOTICES.md`.  The Task 1 LED/UART test
program, Task 3 hash utility and tests, OpenCV testbed, reports, PPT, video
script, Agile workbook and portfolio were prepared for this submission.

## Links

- GitHub repository: <https://github.com/gzq06421/ProjectRobot2_2026>
- Demo video: <[Bilibili video URL]>
- Portfolio: <https://gzq06421.github.io/ProjectRobot2_2026/portfolio/>

Replace the bracketed placeholders before submission.

## Licence

The student code is released under the MIT licence.  Third-party components
(OpenCV, OpenCV Zoo models, micro:bit MicroPython, MaixPy/K210, the Yahboom
course kit) remain under their own licences.  See `docs/` for attributions.
