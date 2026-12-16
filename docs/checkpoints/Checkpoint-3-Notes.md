# Checkpoint 3 (Final) — Team Notes

| Field | Value |
| --- | --- |
| Project | Department Course Timetable Management System (SENG 271, Team 24) |
| Code base | Code v4 (tag `code-v4`, commit 35de0c7) plus the Code v5 and Code v6 work described here; not yet committed or tagged |
| Date | 16.12.2026 |
| Member 1 | İbrahim Can Tamursoylu · x1nboots |
| Member 2 | [Name Surname] · [GitHub username] (to be added) |

Working notes for the team: what was added for Code v5 and Code v6, how it was tested, the Checkpoint 3 checklist and the AI-use declaration. The official documents are `docs/requirements/SRS-final.pdf`, `docs/design/SDD-final.pdf`, `docs/testing/Test-Results.pdf` and the README; the release notes to paste into the GitHub releases are in `tools/release-notes/`.

## 1. What was added (Code v5 and Code v6)

| File | Responsibility |
| --- | --- |
| `src/SoftConstraintChecker.java` (new, v5) | SC-01 (theory before laboratory, switched off by LAB_BEFORE_THEORY), SC-02 (instructor preferred periods, preferred fixed time), SC-03 (gaps of ≥ 2 free hours between sessions of a year group on one day). Returns warning texts; never changes an assignment. |
| `src/AssignmentEditor.java` (new, v5) | Manual modification shared by console and GUI: `findSession`, `checkMove` (detaches the session, runs the same `ConstraintChecker.checkAll`, restores), `previewWarnings`, `apply` (keeps the list position; removes the session from the unscheduled list when placed by hand), `remove` (reason "Removed by the coordinator (option 6)"). Recomputes all warnings after a change. |
| `src/Scheduler.java` (v5, v6) | Slot points in `candidateSlots` (+4 preferred fixed time, +2 after the theory block = SC-01, +1 preferred period = SC-02; stable sort keeps Monday-first order), `theoryBlockToFollow`, `checkSoftConstraints` prints `[WARN]` lines after the `[OK]` line, `checkGaps` at the end of `generate` (flowchart element 11), `suggestTime` for the classroom request (first slot at which the year group and the instructor are free). |
| `src/ReportWriter.java` (v5, v6) | One `build…` method per text, used by `print…` (screen) and `write…`/`saveAll` (files), so screen and file are identical; `noRoomSummary`, `classroomRequestPath`, `saveText` (creates `output/`), `saveAll` (six files). |
| `src/Timetable.java` (v5, v6) | `findUnscheduled`, `removeUnscheduled`, `getNoRoomSessions`, `getAllSessions`, `setWarnings`. |
| `src/ConsoleMenu.java` (v5, v6) | Options 6, 7, 8 (Screens 6, 7, file output) with the confirmations of the assignment; helpers `readSlot`, `readRoom`, `readLine`. |
| `src/GuiMain.java`, `MainWindow.java`, `TimetablePanel.java`, `TimetableTableModel.java`, `ConsoleCapture.java` (new, v5) | Swing window with the same options as the console menu (see Checkpoint 3 GUI design in SDD Final §8.1). |
| `src/ModifyPanel.java` (new, v5), `src/ClassroomRequestPanel.java` (new, v6) | GUI Screens 6 and 7: forms that call `AssignmentEditor`, `Scheduler.suggestTime` and `ReportWriter`; violated hard constraints in red, confirmations as dialogs. |
| `tests/data/soft-constraints/` (new) | Dataset that produces exactly one SC-01, one SC-02 and one SC-03 warning (TC-08, TC-21). |
| `tests/run_tests.sh`, `tests/GuiSmokeTest.java` | 21 scenarios, numbered as in the Test Results template (TC-01 … TC-14) plus TC-15 … TC-21; the GUI test covers options 1–8 and the nine dialog flows (69 checks) and saves screenshots. |
| `tools/docs/testresults.py` (new) | Runs the test script and writes `docs/testing/Test-Results.pdf` with the real statuses and outputs. |
| `tools/docs/sdd.py`, `srs.py`, `tools/diagrams/make_diagrams.py` | SDD/SRS Final (version 3), class diagram v3 (29 classes), flowchart v3 (elements 4, 9, 11 name the soft-constraint steps). v1/v2 output verified byte-identical to the committed generator. |
| `.gitignore` | `output/*.txt` is no longer ignored: the Test Results template asks for the generated sample files to be committed. |

Design rule followed everywhere: both interfaces call the same classes; no rule is implemented twice. The previous checkpoint submissions (SRS/SDD v1/v2 PDFs, Checkpoint 1 and 2 reports, tags `code-v1`, `code-v4`) were not modified.

## 2. How to run

```
javac -d out src/*.java
java -cp out Main                                  # console menu
java -cp out GuiMain                               # Swing window
java -cp out Main tests/data/soft-constraints      # dataset with SC-01, SC-02, SC-03 warnings
bash tests/run_tests.sh                            # 21 scenarios; regenerates output/*.txt from the sample data
python3 tools/docs/testresults.py                  # Test-Results.pdf from a fresh test run
python3 tools/docs/build_docs.py final             # SRS-final.pdf, SDD-final.pdf
python3 tools/diagrams/make_diagrams.py 3 && python3 tools/diagrams/check_consistency.py
```

Suggested demonstration order (sample data): 1 → 2 (Screen 3, 7/3, three red `[FAIL]` lines, 0 warnings) → 3, year 2 → 5 → 6: `SENG203-L` to Mon 11:00 B202 (rejected: HC-01, HC-02, HC-03), then Tue 13:00 B202 (applied) → 6: `SENG401-L` to Mon 15:00 B202 (hard constraints OK, SC-02 and SC-03 warnings, answer n) → 6: remove `SENG401-T` → 5 (now four rows) → 7, 2, y (e-mail, file) → 8 (six files) → 0. Then `java -cp out Main tests/data/soft-constraints`, 1, 2, 5 for the three warnings. Questions to be ready for: why first-fit (SDD §5, §6.5), why slot points instead of a second search (design decision 11), why the session is detached before a manual check (design decision 12), what SC-03 counts as a gap (two or more free hours between two sessions of the same year group on the same day, not before the first or after the last session).

## 3. Testing done on 16.12.2026

| Test | What was done | Result |
| --- | --- | --- |
| `bash tests/run_tests.sh` | 21 scenarios: TC-01 … TC-14 of the template (incl. TC-08 SC-01, TC-11 e-mail, TC-13 manual modification), TC-15 … TC-21 (invalid menu option, HC-06, HC-09, missing file, GUI smoke test, file output, SC-02/SC-03) | 21 PASS, 0 FAIL (`docs/testing/Test-Results.pdf`) |
| TC-19 GUI smoke test | `tests/GuiSmokeTest.java`: options 1–8 through `MainWindow`, 69 checks: values compared with the console results (grid cells, tables, rejected move with `[X] HC-02 …`, accepted move, soft-constraint stop, removal, e-mail draft and file, six saved files, red marking of an overlapping cell) and the nine dialog flows with scripted Yes/No answers (`MainWindow.setDialogHandlers`) | PASS; 11 screenshots inspected (`java -cp out GuiSmokeTest out/screenshots`) |
| Console options 6/7/8 | Piped session on the sample data (TC-13, TC-11, TC-20) and the demonstration order above | as described |
| Design consistency | `python3 tools/diagrams/check_consistency.py` (diagram v3 vs. `src/`) | CONSISTENT, 29/29 classes |
| Documents | v1/v2 SRS and SDD regenerated from the new generator and compared with the committed generator (HEAD) | byte-identical HTML; `SRS-final.pdf` 13 pages, `SDD-final.pdf` 26 pages, `Test-Results.pdf` 13 pages |
| Final code review (16.12.2026) | Independent read-through of the new code for duplicated logic, unused code and bugs; findings fixed and all checks above repeated | 2 small bugs fixed (console option 6 asked for a room after an invalid day; a failed reload kept the old timetable), the 'Remove assignment' button of Screen 6 was clipped and is now on its own row, `Scheduler.lastTimetable` replaced by a parameter, the never-called `Timetable.isInstructorFree/isRoomFree/isYearGroupFree` removed, HC-07/HC-09 now use `Instructor.isAvailable` / `Room.isAvailable`, duplicated red-text and table helpers shared through `MainWindow` |

**Dialog flows (automated on 16.12.2026):** options 2–8 before loading, options 3–8 before generating, generate twice, reload after generation, the soft-constraint Yes/No question and the removal confirmation of Screen 6, option 7 when no NO ROOM session exists, a missing input file and the exit question are run by `GuiSmokeTest.dialogTests` with scripted answers; the window shows the same texts in `JOptionPane` dialogs. **Still by hand (not yet performed):** the look of those dialogs in a live session, the "Change data folder…" file chooser, and "Exit → Yes" (ends the program, so it is not automated). BUG-02 (`[WARN]` before `[OK]`) was found and fixed during the Code v5 work; see the defect log of Test-Results.pdf.

Environment: OpenJDK 21.0.13, Ubuntu 24.04 (Wayland desktop, Swing through XWayland).

## 4. Checkpoint 3 checklist (assignment §8.3, §12; deliverable map of the Overview)

| Item | Status |
| --- | --- |
| Functional automatic timetable generation | Done (Code v4), console and GUI |
| All mandatory scheduling constraints HC-01 … HC-09 | Done (Code v4); reused by manual modification (Code v5); TC-02 … TC-07, TC-13, TC-16, TC-17 |
| Consideration of scheduling preferences SC-01 … SC-04 | Done (Code v5): slot points + `[WARN]` lines + SC-03 gap check; TC-01, TC-08, TC-21 |
| Fixed-time courses and special requests | Done (FIXED_TIME mandatory/preferred, SPECIFIC_ROOM, INSTRUCTOR_UNAVAILABLE_DAY, LAB_BEFORE_THEORY); TC-06, TC-07, TC-14 |
| Automatic conflict detection, alternative attempts, unscheduled report | Done (Code v4); TC-09, TC-10 |
| Manual timetable modification (Screen 6) | Done (Code v5), both interfaces; TC-13, TC-19 |
| Classroom request email generation (Screen 7) | Done (Code v6), both interfaces, saved to `output/classroom_request_<COURSE>.txt`; TC-11, TC-19 |
| Save timetable to file (option 8) | Done (Code v6): six files; TC-20 |
| Handling of common input errors | Done (Code v4); TC-12, TC-15, TC-18 |
| Manual testing, `docs/testing/Test-Results.pdf` | Done: 21 scenarios, defect log (BUG-01, BUG-02), sample outputs, AI declaration. The commit hash in Section 1 is "[to be filled in]" until the code is committed; regenerate with `python3 tools/docs/testresults.py` after committing if the hash should appear. |
| Project report: `SRS-final.pdf`, `SDD-final.pdf` | Done (version "Final", 16.12.2026). If the instructor publishes a Checkpoint 3 report template, that report is still to be written. |
| README | Done (launch commands for both interfaces, menu, outputs, versions, testing, limitations) |
| Sample outputs committed in `output/` | Files generated from `data/` (`timetable_year1-4.txt`, `timetable_all.txt`, `unscheduled_sessions.txt`, `classroom_request_SENG201.txt`); `.gitignore` updated so that they can be committed |
| GitHub version history: tags `code-v5`, `code-v6`, `final`, release notes | **Open, manual:** commit the Code v5 and v6 work as one commit (it was developed in one session, so no separate v5 state exists; the tags `code-v5` and `code-v6` will point to the same commit and both release notes say so), create the tags and releases with `tools/release-notes/code-v5.md`, `code-v6.md`, `final.md`; fill in the commit hashes and the contributions table |
| Member 2 | **Open:** name and GitHub user name are placeholders in README, cover pages, release notes; member 2's commits and review are pending |
| Live demonstration | Order in §2; algorithm questions in `Checkpoint-2-Demo-Notes.md` and SDD Final §5, §6 |
| GUI (optional) | Done: Swing, no external libraries, all nine options |

## 5. AI-Use Declaration

| Tool | Used for | How the result was checked |
| --- | --- | --- |
| Claude Code (Anthropic, model Claude Fable 5.1), used by member 1 in VS Code, 16.12.2026 | Inspecting the repository and the course documents; writing the Code v5/v6 classes and changes listed in §1 (SoftConstraintChecker, AssignmentEditor, Scheduler/ReportWriter/Timetable/ConsoleMenu changes, the seven Swing classes), the test dataset, the test script changes and `GuiSmokeTest`, the Test-Results generator, the SRS/SDD Final texts, the class diagram v3 and flowchart v3 models, the README, the release-note drafts and these notes. | Checks run by the tool in the same session (§3): compilation with JDK 21, `bash tests/run_tests.sh` 21/21 PASS, GUI screenshots inspected, `check_consistency.py` CONSISTENT, v1/v2 documents byte-identical, PDFs rendered and read. **Pending (not done yet):** both members read every new class and rehearse explaining it (the course requires that nothing is submitted that the team cannot explain); member 2 review of all changes and documents; the manual GUI dialog checks listed in §3. |
