# Final — Final release (Checkpoint 3)

**Team:** Team 24 · **Tag:** `final` · **Commit:** [fill in after committing] · **Date:** [DD.MM.2026, fill in]

## Implemented in this version
| Requirement / constraint | What works now | Menu option / screen |
| --- | --- | --- |
| FR-01 – FR-38, NFR-01 – NFR-05 | All requirements of the SRS Final are implemented: data loading with error handling, automatic scheduling, Screens 2–7, file output, console and Swing interfaces | Options 1–8, GUI |
| HC-01 – HC-09 | Checked by `ConstraintChecker.checkAll` in the automatic generation and in manual modifications | Options 2, 6 |
| SC-01 – SC-03 | Slot order and `[WARN]` lines; SC-04 holds by construction | Options 2, 5, 6 |

Code changes since Code v6 are the small clean-ups of the final review listed below. This release adds the final documents:
`docs/requirements/SRS-final.pdf`, `docs/design/SDD-final.pdf` (class diagram v3, flowchart v3), `docs/testing/Test-Results.pdf`, README.

## Changes since the previous version
- Classes added: none
- Classes or methods changed (final review, 16.12.2026): `Scheduler` (`candidateSlots(session, store, timetable)` with the helpers `slotPoints` and `preferredTime`; the `lastTimetable` attribute removed), `Timetable` (never-called `isInstructorFree`, `isRoomFree`, `isYearGroupFree` removed), `ConstraintChecker` (HC-07/HC-09 use `Instructor.isAvailable` / `Room.isAvailable`), `MainWindow` (shared helpers `showLog`, `instructorText`, `readOnlyModel`, also used by `ModifyPanel` and `TimetablePanel`), `ModifyPanel` (buttons on their own row; confirmation flag instead of a text search), `ConsoleMenu.readSlot` (strict `HH:00` input); window layout: default size 1280 × 800 (resizable, minimum 1000 × 650, centred), 14 px default font, 18 px headings, larger buttons and spacing, taller table rows (`MainWindow.setDefaultFontSize`, `button`, `heading`, `table` helpers); tooltip with the full text of a truncated table cell (`MainWindow.table`); the Yes/No questions and messages go through `MainWindow.confirm` / `error` / `info` and can be replaced by `setDialogHandlers` so that `GuiSmokeTest.dialogTests` runs the nine dialog flows without blocking (`ModifyPanel.applyClicked` / `removeClicked` are public for the same reason)
- Bugs fixed: console option 6 asked for a room after an invalid day or time; a failed reload (option 1 with a missing file) kept the old timetable in both interfaces; the "Remove assignment" button of the window was clipped at the right edge

## How to run and what to try
1. `javac -d out src/*.java` then `java -cp out Main` (console) or `java -cp out GuiMain` (window)
2. `1`, `2`, `3` + `2`, `5`, `6`, `7`, `8`, `0` on the sample data in `data/` (see README, "Sample session")
3. `bash tests/run_tests.sh`: 21 scenarios PASS

## Design changes
- [x] Class diagram v3 updated for the clean-up above (SDD Final matches `src/`: `python3 tools/diagrams/check_consistency.py` prints CONSISTENT, 29 classes); flowchart unchanged

## Known issues
- No open defects; limitations in SDD Final Section 6.5 and README "Known Limitations".

## Contributions
| Member | Work in this version | Number of commits |
| --- | --- | --- |
| İbrahim Can Tamursoylu (x1nboots) | Final SRS/SDD/Test Results, README, release notes | [fill in] |
| [Member 2 name] | [to be completed] | [fill in] |

## Plan for the next version
- None (final release).
