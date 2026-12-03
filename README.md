# Department Course Timetable Management System

A stand-alone Java console application that reads course, instructor, room and special-request data from text files and builds a weekly department timetable while respecting the scheduling constraints (SENG 271 term project, Team 24).

## Team
| Name | GitHub |
| --- | --- |
| İbrahim Can Tamursoylu | [@x1nboots](https://github.com/x1nboots) |
| [Name Surname] | [@username] |

## Requirements
- Java 21 or later (developed and tested with OpenJDK 21 on Ubuntu 24.04)
- External libraries: none

## How to Compile and Run
From the repository root:

    javac -d out src/*.java
    java -cp out Main

In VS Code: open the repository folder, install the "Extension Pack for Java", open `src/Main.java` and press *Run*. The compiled classes go to `out/`, which is not committed.

## Input Files
| File | Format | Content |
| --- | --- | --- |
| data/courses.csv | CSV | Courses and curriculum |
| data/instructors.txt | TXT | Instructor availability |
| data/rooms.csv | CSV | Rooms and laboratories |
| data/constraints.txt | TXT | Special scheduling requests |

The file formats are described in Section 5 of the SRS: CSV files have a header line, TXT files use `|` as separator, lines starting with `#` are ignored, periods are written `Day HH:00-HH:00`. Faulty records are skipped with a warning naming the file, line and value; a missing file is reported and nothing is loaded.

Another data folder can be given as program argument, e.g. `java -cp out Main tests/data/room-conflict`.

## Using the Application
| Menu option | What it does |
| --- | --- |
| 1 | Load the four input files from `data/`; shows one line per file, the warnings and a summary (Screen 2) |
| 2 | Generate the timetable automatically: fixed-time requests first, then a first-fit search for every remaining session, one `[OK]`/`[FAIL]` line per session and a summary (Screen 3) |
| 3 | View the weekly timetable of one year group as a day × hour grid with session details and that year's unscheduled sessions (Screen 4) |
| 4 | View all scheduled sessions (session, title, instructor, day and time, room) |
| 5 | View unscheduled sessions (NO ROOM / CONSTRAINT with the reason) and warnings (Screen 5) |
| 6 | Modify or remove an assignment (Code v5) |
| 7 | Generate a classroom request e-mail draft (Code v6) |
| 8 | Save the timetable and reports to `output/` (Code v6) |
| 0 | Exit |

An invalid choice (for example `9` or `abc`) is rejected with a message and the menu is shown again. Options 2–8 explain what has to be done first (load data, generate a timetable); options 6–8 are planned for Code v5/v6 and say so.

Sample session with the data in `data/` (Code v4):

    1   -> 6 courses, 5 instructors, 4 rooms, 4 requests loaded; 2 warnings (invalid record, unknown course)
    2   -> 7 of 10 sessions scheduled; SENG101-L and SENG201-L are NO ROOM (no laboratory for 70/55 students),
           SENG305-T is CONSTRAINT (fixed on Friday, but Dr. Sahin is unavailable on Friday)
    3, 2 -> weekly grid of Year 2
    5   -> unscheduled sessions with problem type and reason

## Outputs
Generated files are saved in `output/`: weekly timetables per year group, the unscheduled sessions report and classroom request e-mail drafts (`output/classroom_request_<COURSE>.txt`). File output is planned for Code v6; in Code v4 all results are shown on the console.

## Repository Structure
    docs/requirements/   SRS versions
    docs/design/         SDD versions and diagram source files (.drawio, .png)
    docs/testing/        Test results
    docs/checkpoints/    Checkpoint reports
    data/                Input files
    src/                 Java source code (one file per class, default package)
    tests/               run_tests.sh (runs the Checkpoint 2 test scenarios) and tests/data/<scenario>/ input sets
    output/              Generated timetables and emails
    tools/diagrams/      make_diagrams.py (class diagram + flowchart as PNG and .drawio),
                         check_consistency.py (compares the diagram with src/)
    tools/docs/          build_docs.py (exports SRS, SDD and checkpoint report PDFs)
    tools/release-notes/ Code Version Notes to paste into each GitHub release

## Versions
| Version | Tag | Date | Summary |
| --- | --- | --- | --- |
| Code v1 | code-v1 | 296fb80 | Project skeleton and main menu |
| Code v4 | code-v4 | (to be tagged) | Input file processing, automatic scheduling with HC-01 to HC-09, Screens 2–5 (Checkpoint 2) |

## Testing
    bash tests/run_tests.sh

Compiles the program, runs the 14 Checkpoint 2 scenarios (TC-01 to TC-14 of the Test Results template plus the room-availability scenario TC-13) with piped menu input on the folders in `tests/data/` and the sample data, and prints PASS/FAIL per scenario. The console output of each run is kept in `out/test-output/`. Every scenario can also be run by hand with `java -cp out Main tests/data/<scenario>`.

## Known Limitations
- First-fit without backtracking: a session placed early is never moved, so a session can stay unscheduled although a different order would have found a valid timetable (SDD v2 Section 6.5). The program reports why it failed; it does not claim that no timetable exists.
- Soft constraints SC-01 to SC-04 only influence the search order (the instructor's preferred periods are tried first); warnings for violated preferences are planned for Code v5, so the warnings list is still empty.
- Options 6 (modify/remove), 7 (classroom request e-mail) and 8 (save to file) are not implemented yet (Code v5/v6); the e-mail text builder already exists in `ReportWriter`.
- The views show the instructor id (e.g. I01); the instructor name appears in the HC-07 messages.
- The sample files in `data/` encode the dataset of assignment Section 4 in the team's proposed formats (SRS Section 5); the formats are subject to instructor approval.

## Regenerating the documents
    python3 tools/diagrams/make_diagrams.py     # diagrams -> docs/design/*.png, *.drawio
    python3 tools/diagrams/check_consistency.py # diagram vs. src/ (must print CONSISTENT)
    python3 tools/docs/build_docs.py            # SRS, SDD and Checkpoint 1 PDFs (needs LibreOffice, poppler-utils, Pillow)
    python3 tools/docs/checkpoint2.py           # Checkpoint 2 PDF from docs/checkpoints/Checkpoint-2-Report.md

## Documents
- SRS: docs/requirements/SRS-v1.pdf, SRS-v2.pdf
- SDD: docs/design/SDD-v1.pdf, SDD-v2.pdf (diagram sources: class-diagram-v2.drawio, scheduling-flowchart-v2.drawio)
- Checkpoint reports: docs/checkpoints/Checkpoint-1-Report.pdf, docs/checkpoints/Checkpoint-2-Report.pdf (source: Checkpoint-2-Report.md, with Checkpoint-2-Demo-Notes.md)
- Test results: docs/testing/Test-Results.pdf (from Code v6)
