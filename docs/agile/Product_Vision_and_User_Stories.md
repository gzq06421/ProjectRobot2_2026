# Product vision and user stories

## Product vision

A small, safe classroom robot that recognises three consenting faces, shows the
result as a number on its LED matrix, and demonstrates how to protect face data
with a salted hash instead of storing plaintext labels.

## Epics

- **E1 - Robot platform:** reuse the Project 4 micro:bit robot and verify power,
  motors, camera and UART.
- **E2 - LED output:** show the numbers 1, 2 and 3 on the 5x5 LED matrix.
- **E3 - Face recognition:** enrol three faces and map each face to a number.
- **E4 - Data protection:** hash the recognised face label with a random salt.
- **E5 - Demonstration and release:** tests, 5-minute video, reports, PPT and a
  merged GitHub release.

## User stories

| ID | User story | Acceptance criteria | Priority | Points | Sprint |
|---|---|---|---|---|---|
| US1 | As a developer, I want to reuse and verify the micro:bit robot platform so that the vision functions can be added to a working base. | Robot powers on; motors respond; camera is connected; UART link works. | Must | 5 | Sprint 1 |
| US2 | As a user, I want the LED matrix to show 1, 2 and 3 so that the number output is visible. | All three numbers display clearly and can be selected. | Must | 3 | Sprint 1 |
| US3 | As a team, I want a GitHub repository with role branches, a backlog and a burndown chart so that the Agile process is documented. | Branches exist; main receives merges; Excel backlog and burndown are updated. | Should | 3 | Sprint 1 |
| US4 | As a user, I want to enrol three faces so that the robot can recognise them. | Three consenting faces are enrolled as IDs 1-3; no real names are required. | Must | 3 | Sprint 2 |
| US5 | As a user, I want the robot to recognise an enrolled face and map it to a number so that the result is visible. | Each enrolled face maps to the correct number; unknown faces are rejected. | Must | 5 | Sprint 2 |
| US6 | As a user, I want the recognised number to appear on the micro:bit LED matrix so that the result is shown on the robot. | K210 sends the face ID over UART; the micro:bit displays the matching number. | Must | 3 | Sprint 2 |
| US7 | As a privacy-conscious user, I want recognised face labels to be hashed so that plaintext labels are not stored in the protected file. | A salted SHA-256 hash is generated; verification works; the label is absent from the protected JSON. | Must | 5 | Sprint 3 |
| US8 | As a student, I want a test log and a demo video so that the work can be assessed. | A 5-minute video shows the setup, LED numbers, face recognition and hash output; no Chinese text. | Must | 3 | Sprint 3 |
| US9 | As a student, I want final reports, a PPT and a clean release so that the submission is complete. | Tech Report, Socio-Technical Report, CDP and PPT are ready; main is merged; URLs are on the cover. | Must | 3 | Sprint 3 |

Total: 33 story points.  Priorities use MoSCoW (Must, Should, Could, Won't).

## Could / Won't this time

- Could: play a short tune when a face is recognised; add a fourth face;
  display the result on a phone.
- Won't this time: cloud storage, emotion recognition, liveness detection,
  high-security access control.  These are outside the coursework scope and
  would need a privacy impact assessment.
