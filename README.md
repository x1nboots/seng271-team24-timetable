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

The file formats are described in Section 5 of the SRS. File reading is planned for Code v2; in Code v1 option 1 only reports which files it will read.

## Using the Application
| Menu option | What it does |
| --- | --- |
| 1 | Load input data from `data/` (file reading is implemented in Code v2) |
| 2 | Generate the timetable automatically (algorithm in Code v3–v4) |
| 3 | View the weekly timetable of one year group as a day × hour grid |
| 4 | View all scheduled sessions |
| 5 | View unscheduled sessions (NO ROOM / CONSTRAINT) and warnings |
| 6 | Modify or remove an assignment (Code v5) |
| 7 | Generate a classroom request e-mail draft (Code v6) |
| 8 | Save the timetable and reports to `output/` (Code v6) |
| 0 | Exit |

An invalid choice (for example `9` or `abc`) is rejected with a message and the menu is shown again. Options 2–8 explain what has to be done first (load data, generate a timetable) or which code version implements them.

## Outputs
Generated files are saved in `output/`: weekly timetables per year group, the unscheduled sessions report and classroom request e-mail drafts (`output/classroom_request_<COURSE>.txt`). No files are generated yet in Code v1.

## Repository Structure
    docs/requirements/   SRS versions
    docs/design/         SDD versions and diagram source files (.drawio, .png)
    docs/testing/        Test results
    docs/checkpoints/    Checkpoint reports
    data/                Input files
    src/                 Java source code (one file per class, default package)
    output/              Generated timetables and emails
    tools/diagrams/      make_diagrams.py (class diagram + flowchart as PNG and .drawio),
                         check_consistency.py (compares the diagram with src/)
    tools/docs/          build_docs.py (exports SRS, SDD and checkpoint report PDFs)
    tools/release-notes/ Code Version Notes to paste into each GitHub release

## Versions
| Version | Tag | Date | Summary |
| --- | --- | --- | --- |
| Code v1 | code-v1 | [not tagged yet] | Project skeleton and main menu |

## Known Limitations
- Code v1 is a skeleton: the menu runs and all 20 classes of the SDD v2 class diagram exist, but input files are not read yet and no scheduling is performed; the sample files in `data/` encode the dataset of assignment Section 4 in the team's proposed formats (SRS Section 5).

## Regenerating the documents
    python3 tools/diagrams/make_diagrams.py     # diagrams -> docs/design/*.png, *.drawio
    python3 tools/diagrams/check_consistency.py # diagram vs. src/ (must print CONSISTENT)
    python3 tools/docs/build_docs.py            # PDFs (needs LibreOffice, poppler-utils, Pillow)

## Documents
- SRS: docs/requirements/SRS-v1.pdf, SRS-v2.pdf
- SDD: docs/design/SDD-v1.pdf, SDD-v2.pdf (diagram sources: class-diagram-v2.drawio, scheduling-flowchart-v2.drawio)
- Checkpoint reports: docs/checkpoints/Checkpoint-1-Report.pdf
- Test results: docs/testing/Test-Results.pdf (from Code v6)
