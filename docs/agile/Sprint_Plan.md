# Sprint plan

Three 3-day sprints, 11-19 December 2026.  Final submission: 20 December 2026.

| Sprint | Dates | Goal | Stories | Main tasks | Deliverable |
|---|---|---|---|---|---|
| Sprint 1 | 11-13 Dec | Platform, repository and LED numbers | US1, US2, US3 | Check the kit and battery; verify UART; create repo and role branches; write and test `microbit_display.py`; start the burndown | Working robot, LED numbers 1/2/3, repository |
| Sprint 2 | 14-16 Dec | Face enrolment, recognition and number mapping | US4, US5, US6 | Enrol three faces; tune lighting and distance; test each face; integrate K210 face ID with the LED display; collect review feedback | Face-recognition demo with LED mapping |
| Sprint 3 | 17-19 Dec | Face-data hashing, testing, video and release | US7, US8, US9 | Implement `protect_face_data.py`; verify hashes; record the 5-minute video; write reports and PPT; merge branches and tag v1.0 | Complete submission package |

## Daily stand-up

A ten-minute stand-up each day answered three questions: what was completed
since the last stand-up, what will be done next, and what is blocking progress.
Because the robot kit was shared with a lab partner, the stand-up also confirmed
the equipment slot for the next day.

## Branch strategy

| Branch | Role | Purpose | Final status |
|---|---|---|---|
| `main` | Product Owner / release | Stable release; receives reviewed merges | Kept |
| `product-owner` | Product Owner | Backlog, user stories, burndown | Merged, kept |
| `scrum-master` | Scrum Master | Sprint plan, reviews, retrospective | Merged, kept |
| `developer` | Developer | Code, tests and technical notes | Merged, kept |

Branches were merged into `main` with merge commits at the end of each sprint.
Branches were not deleted, as required by the assignment.
