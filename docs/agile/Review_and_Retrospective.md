# Sprint reviews and retrospectives

## Sprint 1 review (13 December 2026)

**Demonstrated:** the robot powers on, the LED matrix shows 1, 2 and 3, and the
repository, role branches and backlog exist.

**Feedback:** label the cables; put the camera on a fixed bracket; check the
battery before every test.

**Action:** added a wiring checklist, taped cable labels and used a fixed camera
bracket.

## Sprint 2 review (16 December 2026)

**Demonstrated:** three faces are enrolled and recognised; each face shows the
matching number on the LED matrix.

**Feedback:** recognition is sensitive to backlight and to a face that is too
close; the LED number should clear correctly when the face leaves the frame.

**Action:** enrolled extra samples in even light, kept 30-60 cm distance and
avoided a bright window behind the face.  The receiver clears the display when
the programme restarts or button B is pressed.

## Sprint 3 review (19 December 2026)

**Demonstrated:** the hash utility prints salted SHA-256 hashes and verification
rejects a wrong label.

**Feedback:** explain the limits of hashing; the video should be under five
minutes and must show the screen output.

**Action:** added a hash-limitations section and a close-up of the screen output;
trimmed the video to five minutes.

## Retrospective

**What went well**

- Short sprints produced a demonstrable increment every three days.
- The Project 4 robot platform was reused, so the team could focus on the new
  vision and data-protection functions.
- The lab partner's review caught practical issues such as backlight and cable
  labels.

**What to improve**

- Start the demonstration video earlier, during Sprint 2.
- Test the complete UART and LED path in the final lighting.
- Write the reports incrementally instead of leaving them to the last sprint.

**Actions for the next project**

- Reserve the last day for the video and a final checklist.
- Keep a shared equipment calendar from day one.
- Add a buffer day for unexpected hardware faults.
