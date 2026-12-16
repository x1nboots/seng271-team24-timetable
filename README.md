# Department Course Timetable Management System

A stand-alone Java application that reads course, instructor, room and special-request data from text files and builds a weekly department timetable while respecting the scheduling constraints (SENG 271 term project, Team 24). It can be used through a console menu or through a simple Swing window; both interfaces call the same classes.

## Team
| Name | GitHub |
| --- | --- |
| İbrahim Can Tamursoylu | [@x1nboots](https://github.com/x1nboots) |
| [Name Surname] | [@username] |

## Requirements
- Java 21 or later (developed and tested with OpenJDK 21 on Ubuntu 24.04)
- External libraries: none (the GUI uses Java Swing, which is part of the JDK)

## How to Compile and Run
From the repository root:

    javac -d out src/*.java
    java -cp out Main          # console interface (Screen 1 menu)
    java -cp out GuiMain       # graphical interface (Swing window with the same options)

In VS Code: open the repository folder, install the "Extension Pack for Java", open `src/Main.java` (console) or `src/GuiMain.java` (GUI) and press *Run*. The compiled classes go to `out/`, which is not committed.

The GUI needs a desktop session (a display). Both interfaces accept a data folder as program argument (see below); the GUI also has a *Change data folder...* button.

## Input Files
| File | Format | Content |
| --- | --- | --- |
| data/courses.csv | CSV | Courses and curriculum |
| data/instructors.txt | TXT | Instructor availability and preferred periods |
| data/rooms.csv | CSV | Rooms and laboratories |
| data/constraints.txt | TXT | Special scheduling requests |

The file formats are described in Section 5 of the SRS: CSV files have a header line, TXT files use `|` as separator, lines starting with `#` are ignored, periods are written `Day HH:00-HH:00`. Faulty records are skipped with a warning naming the file, line and value; a missing file is reported and nothing is loaded.

Another data folder can be given as program argument, e.g. `java -cp out Main tests/data/soft-constraints` or `java -cp out GuiMain tests/data/room-conflict`.

## Using the Application
| Menu option | What it does |
| --- | --- |
| 1 | Load the four input files from `data/`; shows one line per file, the warnings and a summary (Screen 2) |
| 2 | Generate the timetable automatically: fixed-time requests first, then a first-fit search for every remaining session; one `[OK]`/`[FAIL]` line per session, `[WARN]` lines for violated soft constraints SC-01 to SC-03, and a summary (Screen 3) |
| 3 | View the weekly timetable of one year group as a day × hour grid with session details and that year's unscheduled sessions (Screen 4) |
| 4 | View all scheduled sessions (session, title, instructor, day and time, room) |
| 5 | View unscheduled sessions (NO ROOM / CONSTRAINT with the reason) and the soft-constraint warnings (Screen 5) |
| 6 | Modify or remove an assignment: choose a session, a new day, start time and room; the hard constraints are checked exactly as in the automatic generation, a violation rejects the change, a soft-constraint warning asks for confirmation; a removed or unscheduled session can be placed by hand (Screen 6) |
| 7 | Generate a classroom request e-mail draft for a session without a suitable room, with a suggested time at which the year group and the instructor are free; save it to `output/classroom_request_<COURSE>.txt` (Screen 7) |
| 8 | Save the timetables and reports to `output/` (six files, see Outputs) |
| 0 | Exit |

An invalid choice (for example `9` or `abc`) is rejected with a message and the menu is shown again. Options 2–8 explain what has to be done first (load data, generate a timetable).

**Graphical interface** (`java -cp out GuiMain`): the window shows the same nine options as buttons on the left and the result of the chosen option in the centre. Option 1 shows the Screen 2 text, option 2 the Screen 3 lines with the `[FAIL]` lines in red, option 3 the weekly grid of a year group as a table (occupied cells shaded, a cell with two overlapping sessions red, the unscheduled sessions of that year in red below it), options 4 and 5 the session lists as tables (unscheduled sessions in red). Option 6 is a form (session, new day, start, room) with the buttons *Check and apply* and *Remove assignment*; violated hard constraints are listed in red, soft-constraint warnings and removals ask for confirmation in a dialog. Option 7 shows the NO ROOM sessions in a list, the suggested time and the e-mail draft, with a *Save this email to a file* button; option 8 lists the written files. Error messages ("No input data loaded. Please use option 1 first.") and confirmations (replace an existing timetable, exit) are dialogs. The status bar at the bottom tells what is loaded and generated. The GUI classes (`GuiMain`, `MainWindow`, `TimetablePanel`, `TimetableTableModel`, `ModifyPanel`, `ClassroomRequestPanel`, `ConsoleCapture`) contain no scheduling logic: they call `DataLoader`, `Scheduler`, `AssignmentEditor` and `ReportWriter` exactly as `ConsoleMenu` does.

Sample session with the data in `data/`:

    1          -> 6 courses, 5 instructors, 4 rooms, 4 requests loaded; 2 warnings (invalid record, unknown course)
    2          -> 7 of 10 sessions scheduled; SENG101-L and SENG201-L are NO ROOM (no laboratory for 70/55 students),
                  SENG305-T is CONSTRAINT (fixed on Friday, but Dr. Sahin is unavailable on Friday); 0 warnings
    3, 2       -> weekly grid of Year 2
    5          -> unscheduled sessions with problem type and reason
    6, SENG203-L, 1, Mon, 11:00, B202   -> rejected: HC-01, HC-02, HC-03 listed; y, Tue, 13:00, B202 -> applied
    7, 2, y    -> e-mail draft for SENG201-L, saved to output/classroom_request_SENG201.txt
    8          -> 6 files written to output/

The soft-constraint warnings can be seen with `java -cp out Main tests/data/soft-constraints` (options 1, 2, 5): one SC-01, one SC-02 and one SC-03 warning.

## Outputs
Generated by option 8 and option 7 into `output/` (the committed files are the outputs of the sample data in `data/`):

| File | Content |
| --- | --- |
| output/timetable_year1.txt … timetable_year4.txt | Weekly grid of the year group, session details, unscheduled sessions of the year (Screen 4) |
| output/timetable_all.txt | All scheduled sessions (option 4) |
| output/unscheduled_sessions.txt | Unscheduled sessions with problem type and reason, hints, soft-constraint warnings (Screen 5) |
| output/classroom_request_<COURSE>.txt | Classroom request e-mail draft (Screen 7), e.g. `classroom_request_SENG201.txt` |

## Repository Structure
    docs/requirements/   SRS versions (SRS-v1.pdf, SRS-v2.pdf, SRS-final.pdf)
    docs/design/         SDD versions and diagram source files (.drawio, .png): class-diagram-v3 and scheduling-flowchart-v3 belong to SDD-final.pdf
    docs/testing/        Test-Results.pdf (Code v6 / Final)
    docs/checkpoints/    Checkpoint reports and notes
    data/                Input files (sample data of the assignment)
    src/                 Java source code (one file per class, default package):
                         Main + ConsoleMenu = console; GuiMain + MainWindow + TimetablePanel + TimetableTableModel
                         + ModifyPanel + ClassroomRequestPanel + ConsoleCapture = Swing GUI;
                         DataLoader, DataStore, Scheduler, ConstraintChecker, SoftConstraintChecker, AssignmentEditor,
                         Timetable, ReportWriter and the domain classes are shared by both interfaces
    tests/               run_tests.sh (runs the 21 test scenarios), tests/data/<scenario>/ input sets (11 folders),
                         GuiSmokeTest.java (TC-19, drives the GUI and checks the shown values)
    output/              Generated timetables, reports and e-mail drafts
    tools/diagrams/      make_diagrams.py (class diagram + flowchart as PNG and .drawio),
                         check_consistency.py (compares the diagram with src/)
    tools/docs/          build_docs.py (SRS, SDD and checkpoint report PDFs), testresults.py (Test-Results.pdf from a test run)
    tools/release-notes/ Code Version Notes to paste into each GitHub release

## Versions
| Version | Tag | Date | Summary |
| --- | --- | --- | --- |
| Code v1 | code-v1 | 10.11.2026 (296fb80) | Project skeleton and main menu (Checkpoint 1) |
| Code v4 | code-v4 | 03.12.2026 (35de0c7) | Input file processing, automatic scheduling with HC-01 to HC-09, Screens 2–5 (Checkpoint 2) |
| Code v5 | code-v5 | 16.12.2026 (9db3aaf, same commit as code-v6) | Soft constraints SC-01 to SC-03 with `[WARN]` lines, manual modification (Screen 6), Swing GUI |
| Code v6 | code-v6 | 16.12.2026 (9db3aaf, same commit as code-v5) | Classroom request e-mail (Screen 7), file output (option 8), Test-Results.pdf, GUI for options 6–8 |
| Final | final | (to be tagged) | Final release for Checkpoint 3: SRS-final.pdf, SDD-final.pdf, Test-Results.pdf, this README |

Release notes for each version: `tools/release-notes/code-v*.md`, `final.md`.

## Testing
    bash tests/run_tests.sh

Compiles the program and runs 21 scenarios with piped menu input on the folders in `tests/data/` and the sample data, then prints PASS/FAIL per scenario. TC-01 to TC-14 are the scenarios of the Test Results template with the template's numbers (TC-08 laboratory preference SC-01, TC-11 e-mail, TC-13 manual modification, …); TC-15 to TC-21 are the team's own scenarios (invalid menu option, room type HC-06, room availability HC-09, missing file, GUI smoke test, saving files, SC-02/SC-03 warnings). The console output of each run is kept in `out/test-output/`, and the script finally regenerates the sample files in `output/`. Every scenario can also be run by hand with `java -cp out Main tests/data/<scenario>`. The results are documented in `docs/testing/Test-Results.pdf`.

TC-19 is the GUI smoke test: `tests/GuiSmokeTest.java` opens the window on the sample data, runs options 1–8 through the same methods the buttons call and compares 69 values with the console results (grid cells, tables, a rejected and an accepted modification, a removal, the e-mail draft and the written files, red conflict marking) and runs the nine dialog flows (guards before loading or generating, generate twice, reload, the soft-constraint Yes/No question, the removal confirmation, option 7 without a NO ROOM session, a missing file, exit) with the dialog answers scripted through MainWindow.setDialogHandlers. It needs a display and is skipped otherwise. To run it alone and save a screenshot of every screen:

    javac -d out src/*.java tests/GuiSmokeTest.java
    java -cp out GuiSmokeTest out/screenshots

## Known Limitations
- First-fit without backtracking: a session placed early is never moved, so a session can stay unscheduled although a different order would have found a valid timetable (SDD Final Section 6.5). The program reports why it failed; it does not claim that no timetable exists.
- Soft constraints SC-01 to SC-03 change the order in which slots are tried and produce warnings; they are never enforced and a gap (SC-03) is reported, not repaired. SC-04 (consecutive hours) holds by construction.
- The suggested time in the classroom request considers the year group and the instructor only; no room is checked because, by definition, no suitable room exists for a NO ROOM session.
- Manual modification checks a position chosen by the coordinator; it does not list the free slots or rooms (use the Screen 4 grid).
- The console views show the instructor id (e.g. I01); the GUI tables show name and id. The instructor name also appears in the HC-07 and SC-02 messages.
- The sample files in `data/` encode the dataset of assignment Section 4 in the team's proposed formats (SRS Section 5); the formats are subject to instructor approval.

## Regenerating the documents
    python3 tools/diagrams/make_diagrams.py [1 2 3]   # diagrams -> docs/design/*-v<N>.png, .drawio (default: all versions)
    python3 tools/diagrams/check_consistency.py [3]   # class diagram v3 (default) vs. src/ (must print CONSISTENT); 2 = SDD v2 diagram (Code v1)
    python3 tools/docs/build_docs.py                  # SRS v1/v2, SDD v1/v2 and Checkpoint 1 PDFs (needs LibreOffice, poppler-utils, Pillow)
    python3 tools/docs/build_docs.py final            # SRS-final.pdf and SDD-final.pdf
    python3 tools/docs/testresults.py                 # runs tests/run_tests.sh and writes docs/testing/Test-Results.pdf
    python3 tools/docs/checkpoint2.py                 # Checkpoint 2 PDF from docs/checkpoints/Checkpoint-2-Report.md

The v1 and v2 documents are the Checkpoint 1 submissions and are not changed any more; the Final versions are generated from the same scripts with version 3.

## Documents
- SRS: docs/requirements/SRS-v1.pdf, SRS-v2.pdf, SRS-final.pdf
- SDD: docs/design/SDD-v1.pdf, SDD-v2.pdf, SDD-final.pdf (diagram sources: class-diagram-v3.drawio, scheduling-flowchart-v3.drawio)
- Test results: docs/testing/Test-Results.pdf
- Checkpoint reports: docs/checkpoints/Checkpoint-1-Report.pdf, Checkpoint-2-Report.pdf (source: Checkpoint-2-Report.md, with Checkpoint-2-Demo-Notes.md), Checkpoint-3-Notes.md (team notes for the final demonstration, with the AI-use declaration of the Code v5/v6 work), Checkpoint-3-Demo-Notes.md (demonstration script and likely questions)
- Team agreement (Guide §7.1): docs/team-agreement.md
