#!/usr/bin/env python3
"""
Generates the SDD diagrams of Team 24 (SENG 271):
  - UML class diagram  (docs/design/class-diagram-vN.png + .drawio)
  - scheduling flowchart (docs/design/scheduling-flowchart-vN.png + .drawio)
Only Pillow is needed. Run from the repository root:  python3 tools/diagrams/make_diagrams.py
The class contents of v2 match the Java code of Code v1; v3 (SDD Final) adds the Swing GUI classes
and the methods added since Code v1. Optional arguments select the versions to build, e.g. `3`.
"""
import os, sys, html
from PIL import Image, ImageDraw, ImageFont

FONT_DIR = "/usr/share/fonts/truetype/dejavu/"
F_REG = FONT_DIR + "DejaVuSans.ttf"
F_BOLD = FONT_DIR + "DejaVuSans-Bold.ttf"
F_ITAL = FONT_DIR + "DejaVuSans-Oblique.ttf"
OUT = "docs/design"

# ----------------------------------------------------------------------------
# Class diagram contents
# ----------------------------------------------------------------------------
def class_model(version):
    """Returns (rows, edges). rows = list of lists of class names; classes = dict name -> (stereotype, attrs, methods)."""
    C = {}
    def cls(name, attrs, methods, stereo=None):
        C[name] = (stereo, attrs, methods)

    if version == 1:
        cls("Main", [], ["+ main(args: String[]): void"])
        cls("ConsoleMenu",
            ["- scanner: Scanner", "- dataStore: DataStore", "- scheduler: Scheduler", "- timetable: Timetable"],
            ["+ run(): void", "+ showMenu(): void", "+ readChoice(): int", "+ handleChoice(choice: int): boolean"])
        cls("DataLoader", ["- warnings: List<String>"],
            ["+ loadAll(store: DataStore, folder: String): boolean", "+ loadCourses(path: String): void",
             "+ loadInstructors(path: String): void", "+ loadRooms(path: String): void", "+ loadRequests(path: String): void"])
        cls("DataStore",
            ["- courses: Map<String, Course>", "- instructors: Map<String, Instructor>", "- rooms: Map<String, Room>",
             "- requests: List<SpecialRequest>"],
            ["+ getCourse(code: String): Course", "+ getInstructor(id: String): Instructor", "+ getRoom(id: String): Room"])
        cls("Scheduler", ["- checker: ConstraintChecker"],
            ["+ generate(store: DataStore): Timetable", "- findSlot(session: Session): TimeSlot", "- findRoom(session: Session): Room"])
        cls("ConstraintChecker", [],
            ["+ isValid(session: Session, slot: TimeSlot, room: Room, timetable: Timetable): boolean"])
        cls("ReportWriter", [],
            ["+ printTimetable(timetable: Timetable, year: int): void", "+ writeTimetable(timetable: Timetable, year: int): void",
             "+ writeUnscheduledReport(timetable: Timetable): void", "+ writeClassroomRequestEmail(course: Course): void"])
        cls("Course",
            ["- code: String", "- title: String", "- year: int", "- instructorId: String", "- theoryHours: int",
             "- labHours: int", "- students: int"],
            ["+ createSessions(): List<Session>"])
        cls("Instructor", ["- id: String", "- name: String", "- unavailableSlots: List<TimeSlot>"],
            ["+ isAvailable(slot: TimeSlot): boolean"])
        cls("Room", ["- id: String", "- type: String", "- capacity: int", "- unavailableSlots: List<TimeSlot>"],
            ["+ isSuitableFor(session: Session): boolean", "+ isAvailable(slot: TimeSlot): boolean"])
        cls("Session",
            ["- course: Course", "- type: String  {\"T\" or \"L\"}", "- length: int", "- assignedSlot: TimeSlot", "- assignedRoom: Room"],
            ["+ getId(): String", "+ isScheduled(): boolean", "+ assign(slot: TimeSlot, room: Room): void"])
        cls("SpecialRequest", ["- type: String", "- courseCode: String", "- mandatory: boolean", "- slot: TimeSlot", "- roomId: String"], [])
        cls("Timetable",
            ["- scheduledSessions: List<Session>", "- unscheduled: Map<Session, String>", "- warnings: List<String>"],
            ["+ addScheduled(session: Session): void", "+ addUnscheduled(session: Session, reason: String): void",
             "+ getSessionsForYear(year: int): List<Session>", "+ isInstructorFree(id: String, slot: TimeSlot): boolean",
             "+ isRoomFree(id: String, slot: TimeSlot): boolean", "+ isYearGroupFree(year: int, slot: TimeSlot): boolean"])
        cls("TimeSlot", ["- day: Day", "- startHour: int", "- length: int"],
            ["+ getEndHour(): int", "+ overlaps(other: TimeSlot): boolean"])
        cls("Day", ["MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY"], [], "«enumeration»")
        rows = [["Main", "ConsoleMenu", "ReportWriter"],
                ["DataLoader", "DataStore", "Scheduler", "ConstraintChecker", "Timetable"],
                ["Instructor", "Course", "Session", "Room", "SpecialRequest"],
                ["Day", "TimeSlot"]]
        edges = [
            ("Main", "ConsoleMenu", "dep", "", "«creates»"),
            ("ConsoleMenu", "DataLoader", "assoc", "1", ""), ("ConsoleMenu", "DataStore", "assoc", "1", ""),
            ("ConsoleMenu", "Scheduler", "assoc", "1", ""), ("ConsoleMenu", "Timetable", "assoc", "0..1", ""),
            ("ConsoleMenu", "ReportWriter", "assoc", "1", ""),
            ("DataLoader", "DataStore", "dep", "", "«fills»"),
            ("Scheduler", "ConstraintChecker", "assoc", "1", ""), ("Scheduler", "Timetable", "dep", "", "«creates»"),
            ("ConstraintChecker", "Timetable", "dep", "", "«uses»"), ("ReportWriter", "Timetable", "dep", "", "«uses»"),
            ("DataStore", "Course", "assoc", "*", ""), ("DataStore", "Instructor", "assoc", "*", ""),
            ("DataStore", "Room", "assoc", "*", ""), ("DataStore", "SpecialRequest", "assoc", "*", ""),
            ("Timetable", "Session", "assoc", "*", ""),
            ("Session", "Course", "assoc", "1", ""), ("Session", "Room", "assoc", "0..1", ""),
            ("Session", "TimeSlot", "assoc", "0..1", ""), ("Instructor", "TimeSlot", "assoc", "*", ""),
            ("Room", "TimeSlot", "assoc", "*", ""), ("SpecialRequest", "TimeSlot", "assoc", "0..1", ""),
            ("TimeSlot", "Day", "assoc", "1", ""),
        ]
        return rows, C, edges

    # ---- version 2: matches src/*.java (Code v1) ----
    cls("Main", [], ["+ main(args: String[]): void"])
    cls("ConsoleMenu",
        ["- scanner: Scanner", "- dataStore: DataStore", "- dataLoader: DataLoader", "- scheduler: Scheduler",
         "- checker: ConstraintChecker", "- reportWriter: ReportWriter", "- timetable: Timetable"],
        ["+ run(): void", "+ showMenu(): void", "+ readChoice(): int", "+ handleChoice(choice: int): boolean",
         "- loadData(): void", "- generateTimetable(): void", "- viewTimetableByYear(): void",
         "- viewAllScheduled(): void", "- viewUnscheduled(): void", "- modifyOrRemoveAssignment(): void",
         "- generateClassroomRequest(): void", "- saveTimetable(): void",
         "- requireData(): boolean", "- requireTimetable(): boolean"])
    cls("DataLoader", ["- warnings: List<String>"],
        ["+ loadAll(store: DataStore, folder: String): boolean", "+ loadCourses(store: DataStore, path: String): boolean",
         "+ loadInstructors(store: DataStore, path: String): boolean", "+ loadRooms(store: DataStore, path: String): boolean",
         "+ loadRequests(store: DataStore, path: String): boolean", "+ parseTimeSlot(dayText: String, timeText: String): TimeSlot",
         "+ getWarnings(): List<String>"])
    cls("DataStore",
        ["- courses: Map<String, Course>", "- instructors: Map<String, Instructor>", "- rooms: Map<String, Room>",
         "- requests: List<SpecialRequest>", "- loaded: boolean"],
        ["+ addCourse(course: Course): void", "+ addInstructor(instructor: Instructor): void", "+ addRoom(room: Room): void",
         "+ addRequest(request: SpecialRequest): void", "+ getCourse(code: String): Course",
         "+ getInstructor(id: String): Instructor", "+ getRoom(id: String): Room", "+ isLoaded(): boolean", "+ clear(): void"])
    cls("Scheduler", ["- checker: ConstraintChecker"],
        ["+ generate(store: DataStore): Timetable",
         "- collectSessions(store: DataStore): List<Session>",
         "- placeFixedTimeSessions(sessions, store, timetable): List<Session>",
         "- findFixedTimeRequest(session, store): SpecialRequest",
         "- sortSessions(sessions: List<Session>): void",
         "- placeRemainingSessions(sessions, store, timetable): void",
         "- tryToPlace(session, store, timetable): boolean",
         "- candidateSlots(session, store): List<TimeSlot>",
         "- candidateRooms(session, store): List<Room>",
         "- checkSoftConstraints(session, store, timetable): void"])
    cls("ConstraintChecker", [],
        ["+ checkAll(session, slot, room, timetable, store): List<String>",
         "+ checkInstructorConflict(session, slot, timetable): String   {HC-01}",
         "+ checkRoomConflict(room, slot, timetable): String   {HC-02}",
         "+ checkYearGroupConflict(session, slot, timetable): String   {HC-03}",
         "+ checkWorkingHours(slot: TimeSlot): String   {HC-04}",
         "+ checkRoomCapacity(session: Session, room: Room): String   {HC-05}",
         "+ checkRoomType(session: Session, room: Room): String   {HC-06}",
         "+ checkInstructorAvailability(session, slot, store): String   {HC-07}",
         "+ checkFixedTime(session, slot, store): String   {HC-08}",
         "+ checkRoomAvailability(room: Room, slot: TimeSlot): String   {HC-09}"])
    cls("ReportWriter", ["+ OUTPUT_FOLDER: String = \"output\""],
        ["+ printTimetable(timetable: Timetable, year: int): void", "+ printAllScheduled(timetable: Timetable): void",
         "+ printUnscheduled(timetable: Timetable): void", "+ printWarnings(timetable: Timetable): void",
         "+ buildClassroomRequestEmail(session: Session, suggestedTime: TimeSlot): String",
         "+ writeTimetable(timetable, year: int, path: String): boolean",
         "+ writeUnscheduledReport(timetable, path: String): boolean",
         "+ saveText(text: String, path: String): boolean"])
    cls("Course",
        ["- code: String", "- title: String", "- year: int", "- instructorId: String", "- theoryHours: int",
         "- labHours: int", "- students: int", "- requiredRoomType: RoomType"],
        ["+ createSessions(): List<Session>", "+ getCode(): String", "+ getYear(): int", "+ getStudents(): int"])
    cls("Instructor",
        ["- id: String", "- name: String", "- courseCodes: List<String>", "- unavailableSlots: List<TimeSlot>",
         "- preferredSlots: List<TimeSlot>"],
        ["+ isAvailable(slot: TimeSlot): boolean", "+ prefers(slot: TimeSlot): boolean",
         "+ addCourseCode(courseCode: String): void", "+ addUnavailableSlot(slot: TimeSlot): void",
         "+ addPreferredSlot(slot: TimeSlot): void"])
    cls("Room", ["- id: String", "- type: RoomType", "- capacity: int", "- unavailableSlots: List<TimeSlot>"],
        ["+ isSuitableFor(session: Session): boolean", "+ isAvailable(slot: TimeSlot): boolean",
         "+ addUnavailableSlot(slot: TimeSlot): void"])
    cls("Session",
        ["- course: Course", "- type: SessionType", "- length: int", "- requiredRoomType: RoomType",
         "- assignedSlot: TimeSlot", "- assignedRoom: Room"],
        ["+ getId(): String", "+ isScheduled(): boolean", "+ assign(slot: TimeSlot, room: Room): void",
         "+ clearAssignment(): void"])
    cls("SpecialRequest",
        ["- type: RequestType", "- courseCode: String", "- sessionType: SessionType", "- mandatory: boolean",
         "- slot: TimeSlot", "- roomId: String"],
        ["+ isMandatory(): boolean", "+ appliesTo(session: Session): boolean"])
    cls("UnscheduledSession",
        ["- session: Session", "- problemType: ProblemType", "- reason: String"],
        ["+ getSession(): Session", "+ getProblemType(): ProblemType", "+ getReason(): String"])
    cls("Timetable",
        ["- scheduledSessions: List<Session>", "- unscheduledSessions: List<UnscheduledSession>", "- warnings: List<String>"],
        ["+ addScheduled(session: Session): void", "+ addUnscheduled(unscheduled: UnscheduledSession): void",
         "+ addWarning(warning: String): void", "+ getSessionsForYear(year: int): List<Session>",
         "+ getSessionsForInstructor(instructorId: String): List<Session>", "+ getSessionsForRoom(roomId: String): List<Session>",
         "+ getSessionAt(year: int, day: Day, hour: int): Session", "+ findScheduled(sessionId: String): Session",
         "+ isInstructorFree(instructorId: String, slot: TimeSlot): boolean", "+ isRoomFree(roomId: String, slot: TimeSlot): boolean",
         "+ isYearGroupFree(year: int, slot: TimeSlot): boolean", "+ remove(session: Session): void"])
    cls("TimeSlot", ["+ WORK_START: int = 9", "+ WORK_END: int = 17", "- day: Day", "- startHour: int", "- length: int"],
        ["+ getEndHour(): int", "+ overlaps(other: TimeSlot): boolean", "+ isWithinWorkingHours(): boolean"])
    cls("Day", ["MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY", "- shortName: String"],
        ["+ fromText(text: String): Day"], "«enumeration»")
    cls("RoomType", ["CLASSROOM", "LABORATORY"], ["+ fromText(text: String): RoomType"], "«enumeration»")
    cls("SessionType", ["THEORY", "LABORATORY", "- suffix: String"], ["+ getSuffix(): String"], "«enumeration»")
    cls("RequestType", ["FIXED_TIME", "SPECIFIC_ROOM", "INSTRUCTOR_UNAVAILABLE_DAY", "LAB_BEFORE_THEORY"], [], "«enumeration»")
    cls("ProblemType", ["NO_ROOM", "CONSTRAINT", "- label: String"], ["+ getLabel(): String"], "«enumeration»")
    rows = [["Main", "ConsoleMenu", "ReportWriter"],
            ["DataLoader", "DataStore", "Scheduler", "ConstraintChecker", "Timetable"],
            ["Instructor", "Course", "Session", "Room", "SpecialRequest", "UnscheduledSession"],
            ["Day", "TimeSlot", "RoomType", "SessionType", "RequestType", "ProblemType"]]
    edges = [
        ("Main", "ConsoleMenu", "dep", "", "«creates»"),
        ("ConsoleMenu", "DataLoader", "assoc", "1", ""), ("ConsoleMenu", "DataStore", "assoc", "1", ""),
        ("ConsoleMenu", "Scheduler", "assoc", "1", ""), ("ConsoleMenu", "ConstraintChecker", "assoc", "1", ""),
        ("ConsoleMenu", "Timetable", "assoc", "0..1", ""), ("ConsoleMenu", "ReportWriter", "assoc", "1", ""),
        ("DataLoader", "DataStore", "dep", "", "«fills»"),
        ("Scheduler", "ConstraintChecker", "assoc", "1", ""), ("Scheduler", "Timetable", "dep", "", "«creates»"),
        ("ConstraintChecker", "Timetable", "dep", "", "«uses»"), ("ReportWriter", "Timetable", "dep", "", "«uses»"),
        ("DataStore", "Course", "assoc", "*", ""), ("DataStore", "Instructor", "assoc", "*", ""),
        ("DataStore", "Room", "assoc", "*", ""), ("DataStore", "SpecialRequest", "assoc", "*", ""),
        ("Timetable", "Session", "assoc", "*", "scheduled"), ("Timetable", "UnscheduledSession", "assoc", "*", ""),
        ("UnscheduledSession", "Session", "assoc", "1", ""), ("UnscheduledSession", "ProblemType", "assoc", "1", ""),
        ("Session", "Course", "assoc", "1", ""), ("Session", "Room", "assoc", "0..1", ""),
        ("Session", "TimeSlot", "assoc", "0..1", ""), ("Instructor", "TimeSlot", "assoc", "*", ""),
        ("Room", "TimeSlot", "assoc", "*", ""), ("SpecialRequest", "TimeSlot", "assoc", "0..1", ""),
        ("TimeSlot", "Day", "assoc", "1", ""), ("Room", "RoomType", "assoc", "1", ""),
        ("Session", "SessionType", "assoc", "1", ""), ("SpecialRequest", "RequestType", "assoc", "1", ""),
    ]
    if version == 2:
        return rows, C, edges

    # ---- version 3 (SDD Final): v2 plus Code v5/v6 (soft constraints, manual modification, e-mail, files)
    #      and the Swing GUI ----
    C["Day"] = ("«enumeration»", C["Day"][1], C["Day"][2] + ["+ getFullName(): String"])
    C["ConsoleMenu"] = (None, C["ConsoleMenu"][1] + ["- softChecker: SoftConstraintChecker", "- dataFolder: String"],
                        C["ConsoleMenu"][2] + ["- readSlot(length: int): TimeSlot", "- readRoom(): Room"])
    C["Scheduler"] = (None, ["- checker: ConstraintChecker", "- softChecker: SoftConstraintChecker"],
                      [m.replace("- candidateSlots(session, store)", "- candidateSlots(session, store, timetable)") for m in C["Scheduler"][2]]
                      + ["- slotPoints(slot, wish, theory, instructor): int", "- preferredTime(session, store): TimeSlot",
                         "- theoryBlockToFollow(session, store, timetable): TimeSlot", "- checkGaps(timetable: Timetable): void",
                         "+ suggestTime(session, store, timetable): TimeSlot"])
    # the free-slot helpers of Code v1 were never called (ConstraintChecker lists the sessions itself) and were removed in the Final version
    C["Timetable"] = (None, C["Timetable"][1], [m for m in C["Timetable"][2] if "Free(" not in m] + [
        "+ findUnscheduled(sessionId: String): UnscheduledSession", "+ removeUnscheduled(session: Session): void",
        "+ getNoRoomSessions(): List<UnscheduledSession>", "+ getAllSessions(): List<Session>", "+ setWarnings(warnings: List<String>): void"])
    C["ReportWriter"] = (None, C["ReportWriter"][1], [
        "+ printLoadSummary(store, warnings, folder, ok): void", "+ printGenerationSummary(timetable: Timetable): void",
        "+ printTimetable(timetable: Timetable, year: int): void", "+ buildTimetable(timetable: Timetable, year: int): String",
        "+ printAllScheduled(timetable: Timetable): void", "+ buildAllScheduled(timetable: Timetable): String",
        "+ printUnscheduled(timetable: Timetable): void", "+ buildUnscheduled(timetable: Timetable): String",
        "+ printWarnings(timetable: Timetable): void", "+ buildWarnings(timetable: Timetable): String",
        "+ noRoomSummary(session: Session): String",
        "+ buildClassroomRequestEmail(session: Session, suggestedTime: TimeSlot): String",
        "+ classroomRequestPath(session: Session): String",
        "+ writeTimetable(timetable, year: int, path: String): boolean",
        "+ writeAllScheduled(timetable, path: String): boolean",
        "+ writeUnscheduledReport(timetable, path: String): boolean",
        "+ saveText(text: String, path: String): boolean", "+ saveAll(timetable: Timetable): List<String>"])
    cls("SoftConstraintChecker", ["+ GAP_HOURS: int = 2"],
        ["+ checkSession(session, store, timetable): List<String>",
         "+ checkTheoryBeforeLab(session, store, timetable): String   {SC-01}",
         "+ checkInstructorPreference(session, store): String   {SC-02}",
         "+ checkPreferredTime(session, store): String   {SC-02}",
         "+ checkGaps(timetable, year: int, day: Day): List<String>   {SC-03}",
         "+ checkTimetable(timetable, store): List<String>",
         "+ checkAllGaps(timetable: Timetable): List<String>",
         "+ startsAfter(a: TimeSlot, b: TimeSlot): boolean"])
    cls("AssignmentEditor",
        ["- checker: ConstraintChecker", "- softChecker: SoftConstraintChecker", "- store: DataStore", "- timetable: Timetable"],
        ["+ findSession(sessionId: String): Session", "+ checkMove(session, slot, room): List<String>",
         "+ previewWarnings(session, slot, room): List<String>", "+ apply(session, slot, room): void",
         "+ remove(session: Session, reason: String): void", "- detach(session: Session): int",
         "- restore(session, oldSlot, oldRoom, index): void"])
    cls("GuiMain", [], ["+ main(args: String[]): void"])
    cls("MainWindow",
        ["- dataStore: DataStore", "- dataLoader: DataLoader", "- checker: ConstraintChecker", "- softChecker: SoftConstraintChecker",
         "- scheduler: Scheduler", "- reportWriter: ReportWriter", "- dataFolder: String", "- timetable: Timetable",
         "- timetablePanel: TimetablePanel", "- modifyPanel: ModifyPanel", "- requestPanel: ClassroomRequestPanel",
         "- confirmer: Predicate<String>", "- messenger: Consumer<String>"],
        ["+ loadData(): void", "+ generateTimetable(): void", "+ viewTimetableByYear(): void",
         "+ viewAllScheduled(): void", "+ viewUnscheduled(): void", "+ modifyOrRemoveAssignment(): void",
         "+ generateClassroomRequest(): void", "+ saveTimetable(): void", "+ exit(): void",
         "+ setDataFolder(folder: String): void", "+ setDialogHandlers(confirmer, messenger): void",
         "- chooseDataFolder(): void", "- requireData(): boolean", "- requireTimetable(): boolean",
         "+ showLog(pane: JTextPane, text: String, redMarkers: String...): void", "- updateStatus(): void"], "extends JFrame")
    cls("ModifyPanel",
        ["- sessionBox: JComboBox<String>", "- dayBox: JComboBox<Day>", "- hourBox: JComboBox<String>", "- roomBox: JComboBox<String>",
         "- resultPane: JTextPane", "- editor: AssignmentEditor", "- timetable: Timetable", "- dataStore: DataStore",
         "- confirm: Predicate<String>"],
        ["+ showTimetable(timetable, store, checker, softChecker): void", "+ moveSelected(acceptWarnings: boolean): String",
         "+ removeSelected(): String", "+ applyClicked(): void", "+ removeClicked(): void", "- show(text: String): String"],
        "extends JPanel")
    cls("ClassroomRequestPanel",
        ["- sessionBox: JComboBox<String>", "- draftArea: JTextArea", "- noRoom: List<UnscheduledSession>", "- timetable: Timetable",
         "- dataStore: DataStore", "- scheduler: Scheduler", "- reportWriter: ReportWriter"],
        ["+ showTimetable(timetable, store, scheduler, reportWriter): boolean", "+ saveDraft(): String", "- refresh(): void"],
        "extends JPanel")
    cls("TimetablePanel",
        ["- yearBox: JComboBox<Integer>", "- gridModel: TimetableTableModel", "- detailsModel: DefaultTableModel",
         "- unscheduledArea: JTextArea", "- timetable: Timetable", "- dataStore: DataStore"],
        ["+ showTimetable(timetable: Timetable, store: DataStore, year: int): void", "+ getSelectedYear(): int",
         "+ getGridModel(): TimetableTableModel", "- refresh(): void"], "extends JPanel")
    cls("TimetableTableModel", ["- timetable: Timetable", "- year: int"],
        ["+ setTimetable(timetable: Timetable, year: int): void", "+ getRowCount(): int", "+ getColumnCount(): int",
         "+ getColumnName(column: int): String", "+ getValueAt(row: int, column: int): Object",
         "+ getSessionAt(row: int, column: int): Session", "+ isConflict(row: int, column: int): boolean"],
        "extends AbstractTableModel")
    cls("ConsoleCapture", [], ["+ capture(action: Runnable): String"])
    rows = [["Main", "ConsoleMenu", "ReportWriter", "GuiMain", "MainWindow", "ModifyPanel", "ClassroomRequestPanel", "TimetablePanel", "TimetableTableModel", "ConsoleCapture"],
            ["DataLoader", "DataStore", "Scheduler", "ConstraintChecker", "SoftConstraintChecker", "AssignmentEditor", "Timetable"],
            rows[2], rows[3]]
    edges += [
        ("ConsoleMenu", "SoftConstraintChecker", "assoc", "1", ""), ("ConsoleMenu", "AssignmentEditor", "dep", "", "«creates»"),
        ("Scheduler", "SoftConstraintChecker", "assoc", "1", ""),
        ("AssignmentEditor", "ConstraintChecker", "assoc", "1", ""), ("AssignmentEditor", "SoftConstraintChecker", "assoc", "1", ""),
        ("AssignmentEditor", "Timetable", "assoc", "1", ""),
        ("SoftConstraintChecker", "Timetable", "dep", "", "«uses»"),
        ("GuiMain", "MainWindow", "dep", "", "«creates»"),
        ("MainWindow", "DataLoader", "assoc", "1", ""), ("MainWindow", "DataStore", "assoc", "1", ""),
        ("MainWindow", "Scheduler", "assoc", "1", ""), ("MainWindow", "Timetable", "assoc", "0..1", ""),
        ("MainWindow", "ReportWriter", "assoc", "1", ""), ("MainWindow", "TimetablePanel", "assoc", "1", ""),
        ("MainWindow", "ModifyPanel", "assoc", "1", ""), ("MainWindow", "ClassroomRequestPanel", "assoc", "1", ""),
        ("MainWindow", "ConsoleCapture", "dep", "", "«uses»"),
        ("ModifyPanel", "AssignmentEditor", "assoc", "1", ""),
        ("ClassroomRequestPanel", "Scheduler", "dep", "", "«uses»"), ("ClassroomRequestPanel", "ReportWriter", "dep", "", "«uses»"),
        ("TimetablePanel", "TimetableTableModel", "assoc", "1", ""),
        ("TimetableTableModel", "Timetable", "dep", "", "«reads»"),
    ]
    return rows, C, edges

# ----------------------------------------------------------------------------
# Generic drawing helpers (PNG)
# ----------------------------------------------------------------------------
def arrow_head(d, p_from, p_to, size=16, width=3, color="black"):
    import math
    (x1, y1), (x2, y2) = p_from, p_to
    ang = math.atan2(y2 - y1, x2 - x1)
    for s in (+1, -1):
        a = ang + s * math.radians(28)
        d.line([(x2, y2), (x2 - size * math.cos(a), y2 - size * math.sin(a))], fill=color, width=width)

def poly_line(d, pts, dashed=False, width=3, color="black"):
    import math
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        if not dashed:
            d.line([(x1, y1), (x2, y2)], fill=color, width=width)
        else:
            L = math.hypot(x2 - x1, y2 - y1)
            n = max(1, int(L / 22))
            for i in range(n):
                t0, t1 = i / n, (i + 0.55) / n
                d.line([(x1 + (x2 - x1) * t0, y1 + (y2 - y1) * t0), (x1 + (x2 - x1) * t1, y1 + (y2 - y1) * t1)],
                       fill=color, width=width)

# ----------------------------------------------------------------------------
# Class diagram: layout + PNG + draw.io
# ----------------------------------------------------------------------------
def build_class_diagram(version):
    rows, C, edges = class_model(version)
    f_name, f_body, f_small = ImageFont.truetype(F_BOLD, 26), ImageFont.truetype(F_REG, 21), ImageFont.truetype(F_ITAL, 20)
    PAD, LINE, HEAD, COLGAP, ROWGAP, MARGIN = 14, 29, 44, 120, 190, 60
    boxes = {}
    # sizes
    for name, (stereo, attrs, methods) in C.items():
        texts = attrs + methods
        w = max([f_name.getlength(name)] + [f_body.getlength(t) for t in texts] + ([f_small.getlength(stereo)] if stereo else [])) + 2 * PAD
        h = HEAD + (24 if stereo else 0) + LINE * max(1, len(attrs)) + LINE * max(1, len(methods)) + 2 * 8
        boxes[name] = {"w": int(w), "h": int(h)}
    # an edge between two non-adjacent classes of the first row is drawn as an arc above that row:
    # leave room for it under the title
    over_in_first_row = any(s in rows[0] and t in rows[0] and abs(rows[0].index(s) - rows[0].index(t)) > 1
                            for s, t, *_ in edges)
    y = MARGIN + (110 if over_in_first_row else 0)
    row_widths = []
    for row in rows:
        rw = sum(boxes[n]["w"] for n in row) + COLGAP * (len(row) - 1)
        row_widths.append(rw)
    W = max(row_widths) + 2 * MARGIN
    for row in rows:
        rh = max(boxes[n]["h"] for n in row)
        x = (W - (sum(boxes[n]["w"] for n in row) + COLGAP * (len(row) - 1))) // 2
        for n in row:
            boxes[n].update({"x": x, "y": y, "h": rh, "row": rows.index(row)})
            x += boxes[n]["w"] + COLGAP
        y += rh + ROWGAP
    H = y - ROWGAP + MARGIN + 60
    # legend height
    H += 70

    # --- anchors: spread edge endpoints along the box sides ---
    def center(n):
        b = boxes[n]; return (b["x"] + b["w"] / 2, b["y"] + b["h"] / 2)
    usage = {}  # (name, side) -> list of (otherx, edge index)
    routes = {}
    for i, (s, t, kind, mult, label) in enumerate(edges):
        bs, bt = boxes[s], boxes[t]
        if bs["row"] == bt["row"]:
            idx_s, idx_t = rows[bs["row"]].index(s), rows[bt["row"]].index(t)
            if abs(idx_s - idx_t) == 1:
                routes[i] = ("side",)
                usage.setdefault((s, "right" if idx_t > idx_s else "left"), []).append((center(t)[1], i))
                usage.setdefault((t, "left" if idx_t > idx_s else "right"), []).append((center(s)[1], i))
            else:
                routes[i] = ("over",)
                usage.setdefault((s, "top"), []).append((center(t)[0], i))
                usage.setdefault((t, "top"), []).append((center(s)[0], i))
        elif bs["row"] < bt["row"]:
            routes[i] = ("down",)
            usage.setdefault((s, "bottom"), []).append((center(t)[0], i))
            usage.setdefault((t, "top"), []).append((center(s)[0], i))
        else:
            routes[i] = ("up",)
            usage.setdefault((s, "top"), []).append((center(t)[0], i))
            usage.setdefault((t, "bottom"), []).append((center(s)[0], i))
    anchor = {}
    for (n, side), lst in usage.items():
        lst.sort()
        b = boxes[n]
        k = len(lst)
        for j, (_, i) in enumerate(lst):
            frac = (j + 1) / (k + 1)
            if side == "top": anchor[(i, n)] = (b["x"] + b["w"] * frac, b["y"])
            elif side == "bottom": anchor[(i, n)] = (b["x"] + b["w"] * frac, b["y"] + b["h"])
            elif side == "left": anchor[(i, n)] = (b["x"], b["y"] + b["h"] * frac)
            else: anchor[(i, n)] = (b["x"] + b["w"], b["y"] + b["h"] * frac)

    # --- PNG ---
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)
    title = f"Department Course Timetable Management System - UML Class Diagram (SDD v{version}, Team 24)"
    d.text((MARGIN, 14), title, font=f_name, fill="black")
    for name, (stereo, attrs, methods) in C.items():
        b = boxes[name]
        d.rectangle([b["x"], b["y"], b["x"] + b["w"], b["y"] + b["h"]], outline="black", width=3, fill="#fffdf5")
        cy = b["y"] + 6
        if stereo:
            d.text((b["x"] + b["w"] / 2, cy + 11), stereo, font=f_small, fill="black", anchor="mm"); cy += 24
        d.text((b["x"] + b["w"] / 2, cy + 17), name, font=f_name, fill="black", anchor="mm")
        cy = b["y"] + HEAD + (24 if stereo else 0)
        d.line([b["x"], cy, b["x"] + b["w"], cy], fill="black", width=2)
        cy += 6
        for t in attrs:
            d.text((b["x"] + PAD, cy), t, font=f_body, fill="black"); cy += LINE
        if not attrs: cy += LINE
        cy += 2
        d.line([b["x"], cy, b["x"] + b["w"], cy], fill="black", width=2)
        cy += 6
        for t in methods:
            d.text((b["x"] + PAD, cy), t, font=f_body, fill="black"); cy += LINE
    for i, (s, t, kind, mult, label) in enumerate(edges):
        p1, p2 = anchor[(i, s)], anchor[(i, t)]
        r = routes[i][0]
        if r == "over":
            ytop = boxes[s]["y"] - ROWGAP * 0.42 - (10 if label else 0)
            pts = [p1, (p1[0], ytop), (p2[0], ytop), p2]
        elif r in ("down", "up"):
            pts = [p1, p2]
        else:
            pts = [p1, p2]
        poly_line(d, pts, dashed=(kind == "dep"))
        arrow_head(d, pts[-2], pts[-1])
        # multiplicity at target end
        if mult:
            mx, my = pts[-1]
            dx = 12 if pts[-2][0] <= mx else -12
            if r == "down": d.text((mx + 8, my - 30 - (22 if i % 2 else 0)), mult, font=f_body, fill="#1a3d8f")
            elif r == "up": d.text((mx + 8, my + 6), mult, font=f_body, fill="#1a3d8f")
            elif r == "over": d.text((mx + 8, my - 30), mult, font=f_body, fill="#1a3d8f")
            else: d.text(((pts[0][0] + mx) / 2, my - 22), mult, font=f_body, fill="#1a3d8f", anchor="mm")
        if label:
            lx = (pts[0][0] + pts[-1][0]) / 2; ly = (pts[0][1] + pts[-1][1]) / 2
            if r == "over": ly = pts[1][1] - 24
            if r == "side": ly -= 48
            d.text((lx, ly), label, font=f_small, fill="#1a3d8f", anchor="mm")
    # legend
    ly = H - 60
    d.line([MARGIN, ly, MARGIN + 70, ly], fill="black", width=3); arrow_head(d, (MARGIN, ly), (MARGIN + 70, ly))
    d.text((MARGIN + 85, ly - 12), "association (navigable), multiplicity at the target end", font=f_body, fill="black")
    poly_line(d, [(MARGIN + 700, ly), (MARGIN + 770, ly)], dashed=True); arrow_head(d, (MARGIN + 700, ly), (MARGIN + 770, ly))
    d.text((MARGIN + 785, ly - 12), "dependency (creates / uses / fills)", font=f_body, fill="black")
    d.text((MARGIN + 1250, ly - 12), "Scheduling algorithm: Scheduler.generate() with ConstraintChecker", font=f_body, fill="black")
    png = f"{OUT}/class-diagram-v{version}.png"
    img.save(png, dpi=(220, 220))

    # --- draw.io ---
    S = 0.5  # scale
    cells = ['<mxCell id="0"/>', '<mxCell id="1" parent="0"/>']
    cid = 2
    ids = {}
    for name, (stereo, attrs, methods) in C.items():
        b = boxes[name]
        ids[name] = f"c{cid}"
        val = html.escape(name) if not stereo else f"{html.escape(stereo.strip('«»'))}&lt;br&gt;{html.escape(name)}"
        cells.append(f'<mxCell id="c{cid}" value="{val}" style="swimlane;fontStyle=1;align=center;verticalAlign=top;childLayout=stackLayout;horizontal=1;startSize={40 if stereo else 26};horizontalStack=0;resizeParent=1;resizeParentMax=0;resizeLast=0;collapsible=0;marginBottom=0;html=1;whiteSpace=wrap;" vertex="1" parent="1"><mxGeometry x="{b["x"]*S:.0f}" y="{b["y"]*S:.0f}" width="{b["w"]*S:.0f}" height="{(26 + 20*(len(attrs)+len(methods)) + 8)}" as="geometry"/></mxCell>')
        parent = f"c{cid}"; cid += 1
        for t in attrs:
            cells.append(f'<mxCell id="c{cid}" value="{html.escape(t)}" style="text;strokeColor=none;fillColor=none;align=left;verticalAlign=top;spacingLeft=4;spacingRight=4;overflow=hidden;rotatable=0;points=[[0,0.5],[1,0.5]];portConstraint=eastwest;html=1;" vertex="1" parent="{parent}"><mxGeometry y="26" width="{b["w"]*S:.0f}" height="20" as="geometry"/></mxCell>'); cid += 1
        cells.append(f'<mxCell id="c{cid}" value="" style="line;strokeWidth=1;fillColor=none;align=left;verticalAlign=middle;spacingTop=-1;spacingLeft=3;spacingRight=3;rotatable=0;labelPosition=right;points=[];portConstraint=eastwest;strokeColor=inherit;" vertex="1" parent="{parent}"><mxGeometry y="26" width="{b["w"]*S:.0f}" height="8" as="geometry"/></mxCell>'); cid += 1
        for t in methods:
            cells.append(f'<mxCell id="c{cid}" value="{html.escape(t)}" style="text;strokeColor=none;fillColor=none;align=left;verticalAlign=top;spacingLeft=4;spacingRight=4;overflow=hidden;rotatable=0;points=[[0,0.5],[1,0.5]];portConstraint=eastwest;html=1;" vertex="1" parent="{parent}"><mxGeometry y="26" width="{b["w"]*S:.0f}" height="20" as="geometry"/></mxCell>'); cid += 1
    for i, (s, t, kind, mult, label) in enumerate(edges):
        style = "edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;endArrow=open;endFill=0;" + ("dashed=1;" if kind == "dep" else "")
        cells.append(f'<mxCell id="e{i}" value="{html.escape(label)}" style="{style}" edge="1" parent="1" source="{ids[s]}" target="{ids[t]}"><mxGeometry relative="1" as="geometry"/></mxCell>')
        if mult:
            cells.append(f'<mxCell id="m{i}" value="{html.escape(mult)}" style="edgeLabel;html=1;align=center;verticalAlign=middle;resizable=0;points=[];" vertex="1" connectable="0" parent="e{i}"><mxGeometry x="0.8" relative="1" as="geometry"><mxPoint x="8" y="-8" as="offset"/></mxGeometry></mxCell>')
    xml = ('<mxfile host="make_diagrams.py"><diagram name="Class diagram">'
           f'<mxGraphModel dx="1000" dy="800" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="{int(W*S)+100}" pageHeight="{int(H*S)+100}">'
           '<root>' + "".join(cells) + '</root></mxGraphModel></diagram></mxfile>')
    with open(f"{OUT}/class-diagram-v{version}.drawio", "w") as f:
        f.write(xml)
    print(f"class diagram v{version}: {png} ({W}x{H}), {len(C)} classes, {len(edges)} relationships")

# ----------------------------------------------------------------------------
# Flowchart
# ----------------------------------------------------------------------------
def flow_model(version):
    """nodes: id -> (kind, text, cx, cy, w, h); edges: (src, dst, label, [waypoints])"""
    if version == 1:
        return flow_model_v1()
    N = {}
    X, XR1, XR2, XL = 1150, 1900, 2500, 420   # spine, right columns, left column
    step = 205
    ys = [120 + i * step for i in range(17)]
    def node(i, kind, text, cx, cy, w=640, h=120): N[i] = (kind, text, cx, cy, w, h)
    node("start", "term", "Start: menu option 2\n(Scheduler.generate)", X, ys[0], 460, 90)
    node("n1", "io", "1. Load input data: courses.csv, instructors.txt,\nrooms.csv, constraints.txt (DataLoader.loadAll)\nInvalid record -> warning shown, record skipped", X, ys[1], 760, 130)
    node("d1", "dec", "All files\nloaded?", X, ys[2], 300, 130)
    node("err", "proc", "Show error message\n(missing file / no data)", XR1, ys[2], 460, 100)
    node("end2", "term", "End", XR2 + 150, ys[2], 160, 70)
    node("n1b", "proc", "Create session blocks for every course:\ntheory (T) and laboratory (L), consecutive hours\n(Course.createSessions)", X, ys[3], 760, 120)
    node("n2", "proc", "2. Identify fixed-time sessions: sessions with a mandatory\nFIXED_TIME request (Scheduler.findFixedTimeRequest)", X, ys[4], 820, 110)
    node("d2f", "dec", "Fixed-time session\nnot yet processed?", X, ys[5], 380, 140)
    node("n6f", "proc", "6. Check hard constraints HC-01 ... HC-09\nat the requested time and room\n(ConstraintChecker.checkAll)", XR1 + 40, ys[5], 640, 130)
    node("d7f", "dec", "7. Conflict\ndetected?", XR1 + 40, ys[6], 320, 130)
    node("n9f", "proc", "9. Record the assignment\n(Session.assign,\nTimetable.addScheduled)", XR1 + 40, ys[7], 440, 120)
    node("n10f", "proc", "10. Report CONSTRAINT problem:\na mandatory request is never moved\n(Timetable.addUnscheduled)", XR2 + 150, ys[6], 500, 130)
    node("n2b", "proc", "Order the remaining sessions: longest blocks first,\nthen largest number of students (Scheduler.sortSessions)", X, ys[6], 700, 110)
    node("n3", "proc", "3. Select the next unscheduled session", X, ys[7], 600, 90)
    node("d2", "dec", "Session\nselected?", X, ys[8], 300, 130)
    node("n11", "proc", "11. Complete timetable generation:\n" + ("check gaps per year group and day (SC-03, checkGaps),\n" if version >= 3 else "")
         + "show summary (scheduled / unscheduled / warnings),\nreturn the Timetable to the menu", XL, ys[8], 700 if version >= 3 else 620, 150 if version >= 3 else 130)
    node("end", "term", "End", XL, ys[9], 160, 70)
    node("n4", "proc", "4. Search for the next candidate time slot:\nMon-Fri 09:00-17:00 in order, block of\nconsecutive hours (Scheduler.candidateSlots)"
         + ("\npreferred slots first: SC-02 +1, after the theory block SC-01 +2" if version >= 3 else ""), X, ys[9], 760, 150 if version >= 3 else 130)
    node("d3", "dec", "Slot\nfound?", X, ys[10], 300, 130)
    node("n10", "proc", "10. Record the session as unscheduled with\nproblem type (NO ROOM / CONSTRAINT) and reason\n(Timetable.addUnscheduled)", XL, ys[10], 620, 130)
    node("n5", "proc", "5. Search for the next suitable room:\nright type (HC-06), enough capacity (HC-05),\nsmallest room first (Scheduler.candidateRooms)", X, ys[11], 760, 130)
    node("d4", "dec", "Room\nfound?", X, ys[12], 300, 130)
    node("alt1", "proc", "8. Try alternative:\nnext time slot", XR2, ys[12], 320, 100)
    node("n6", "proc", "6. Check the hard constraints HC-01 ... HC-09\n(ConstraintChecker.checkAll)", X, ys[13], 760, 110)
    node("d5", "dec", "7. Conflict\ndetected?", X, ys[14], 320, 130)
    node("alt2", "proc", "8. Try alternative:\nnext room", XR1, ys[14], 320, 100)
    node("n9", "proc", "9. Record the assignment (Session.assign,\nTimetable.addScheduled); check soft constraints\n"
         + ("SC-01, SC-02 and add [WARN] lines (SoftConstraintChecker.checkSession)" if version >= 3 else "SC-01 ... SC-04 and add warnings (checkSoftConstraints)"), X, ys[15], 820, 130)
    E = [
        ("start", "n1", "", []), ("n1", "d1", "", []),
        ("d1", "err", "no", []), ("err", "end2", "", []),
        ("d1", "n1b", "yes", []), ("n1b", "n2", "", []), ("n2", "d2f", "", []),
        ("d2f", "n6f", "yes", []), ("n6f", "d7f", "", []),
        ("d7f", "n9f", "no", []), ("d7f", "n10f", "yes", []),
        ("n9f", "d2f", "", [(1570, ys[7]), (1570, ys[4] + 105), (X, ys[4] + 105)]),
        ("n10f", "d2f", "", [(XR2 + 150, ys[4] + 105), (X, ys[4] + 105)]),
        ("d2f", "n2b", "no", []), ("n2b", "n3", "", []), ("n3", "d2", "", []),
        ("d2", "n11", "no", []), ("n11", "end", "", []),
        ("d2", "n4", "yes", []), ("n4", "d3", "", []),
        ("d3", "n10", "no", []),
        ("n10", "n3", "", [(60, ys[10]), (60, ys[7])]),
        ("d3", "n5", "yes", []), ("n5", "d4", "", []),
        ("d4", "alt1", "no", []),
        ("alt1", "n4", "", [(XR2, ys[9])]),
        ("d4", "n6", "yes", []), ("n6", "d5", "", []),
        ("d5", "alt2", "yes", []),
        ("alt2", "n5", "", [(XR1, ys[11])]),
        ("d5", "n9", "no", []),
        ("n9", "n3", "", [(60, ys[15]), (60, ys[7])]),
    ]
    return N, E

def flow_model_v1():
    N = {}
    X, XR1, XR2, XL = 1150, 1760, 2080, 420
    step = 205
    ys = [120 + i * step for i in range(15)]
    def node(i, kind, text, cx, cy, w=640, h=120): N[i] = (kind, text, cx, cy, w, h)
    node("start", "term", "Start: menu option 2\n(Generate timetable)", X, ys[0], 460, 90)
    node("n1", "io", "1. Load input data: courses.csv, instructors.txt,\nrooms.csv, constraints.txt (DataLoader.loadAll)\nInvalid record -> warning shown, record skipped", X, ys[1], 760, 130)
    node("d1", "dec", "All files\nloaded?", X, ys[2], 300, 130)
    node("err", "proc", "Show error message\n(missing file / no data)", XR1 + 60, ys[2], 460, 100)
    node("end2", "term", "End", XR2 + 250, ys[2], 160, 70)
    node("n1b", "proc", "Create session blocks for every course:\ntheory (T) and laboratory (L), consecutive hours\n(Course.createSessions)", X, ys[3], 760, 120)
    node("n2", "proc", "2. Identify fixed-time sessions (mandatory requests, HC-08)\nand order the session list: fixed-time first,\nthen longest blocks", X, ys[4], 820, 130)
    node("n3", "proc", "3. Select the next unscheduled session", X, ys[5], 600, 90)
    node("d2", "dec", "Session\nselected?", X, ys[6], 300, 130)
    node("n11", "proc", "11. Complete timetable generation:\nshow summary (scheduled / unscheduled),\nprepare timetables, reports and warnings", XL, ys[6], 560, 130)
    node("end", "term", "End", XL, ys[7], 160, 70)
    node("n4", "proc", "4. Search for the next candidate time slot:\nfixed time if requested, otherwise Mon-Fri 09:00-17:00\nin order, block of consecutive hours", X, ys[7] + 20, 820, 130)
    node("d3", "dec", "Slot\nfound?", X, ys[8] + 30, 300, 130)
    node("n10", "proc", "10. Record the session as unscheduled with\nproblem type (no room / constraint) and reason", XL, ys[8] + 30, 620, 130)
    node("n5", "proc", "5. Search for the next suitable room:\nright type (HC-06), enough capacity (HC-05),\nroom available (HC-09)", X, ys[9] + 40, 760, 130)
    node("d4", "dec", "Room\nfound?", X, ys[10] + 50, 300, 130)
    node("alt1", "proc", "8. Try alternative:\nnext time slot", XR2, ys[10] + 50, 320, 100)
    node("n6", "proc", "6. Check the hard constraints HC-01 ... HC-09", X, ys[11] + 60, 760, 110)
    node("d5", "dec", "7. Conflict\ndetected?", X, ys[12] + 70, 320, 130)
    node("alt2", "proc", "8. Try alternative:\nnext room", XR1, ys[12] + 70, 320, 100)
    node("n9", "proc", "9. Record the assignment\n(Session.assign, Timetable.addScheduled)", X, ys[13] + 80, 760, 130)
    E = [
        ("start", "n1", "", []), ("n1", "d1", "", []),
        ("d1", "err", "no", []), ("err", "end2", "", []),
        ("d1", "n1b", "yes", []), ("n1b", "n2", "", []), ("n2", "n3", "", []), ("n3", "d2", "", []),
        ("d2", "n11", "no", []), ("n11", "end", "", []),
        ("d2", "n4", "yes", []), ("n4", "d3", "", []),
        ("d3", "n10", "no", []),
        ("n10", "n3", "", [(60, ys[8] + 30), (60, ys[5])]),
        ("d3", "n5", "yes", []), ("n5", "d4", "", []),
        ("d4", "alt1", "no", []),
        ("alt1", "n4", "", [(XR2, ys[7] + 20)]),
        ("d4", "n6", "yes", []), ("n6", "d5", "", []),
        ("d5", "alt2", "yes", []),
        ("alt2", "n5", "", [(XR1, ys[9] + 40)]),
        ("d5", "n9", "no", []),
        ("n9", "n3", "", [(60, ys[13] + 80), (60, ys[5])]),
    ]
    return N, E

def build_flowchart(version):
    N, E = flow_model(version)
    f_t, f_b, f_s = ImageFont.truetype(F_BOLD, 26), ImageFont.truetype(F_REG, 22), ImageFont.truetype(F_BOLD, 22)
    W, H = (2420, 3200) if version == 1 else (2900, 3620)
    img = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(img)
    d.text((60, 16), f"Automatic Scheduling Algorithm - Flowchart (SDD v{version}, Team 24)", font=f_t, fill="black")
    def port(n, side):
        k, t, cx, cy, w, h = N[n]
        return {"top": (cx, cy - h / 2), "bottom": (cx, cy + h / 2), "left": (cx - w / 2, cy), "right": (cx + w / 2, cy)}[side]
    for n, (kind, text, cx, cy, w, h) in N.items():
        x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
        fill = {"term": "#e8f0fe", "io": "#fff2cc", "dec": "#f8e5e5", "proc": "#ffffff"}[kind]
        if kind == "term": d.rounded_rectangle([x0, y0, x1, y1], radius=h / 2, outline="black", width=3, fill=fill)
        elif kind == "dec": d.polygon([(cx, y0), (x1, cy), (cx, y1), (x0, cy)], outline="black", width=3, fill=fill)
        elif kind == "io":
            sk = 30; d.polygon([(x0 + sk, y0), (x1, y0), (x1 - sk, y1), (x0, y1)], outline="black", width=3, fill=fill)
        else: d.rectangle([x0, y0, x1, y1], outline="black", width=3, fill=fill)
        lines = text.split("\n")
        ty = cy - (len(lines) * 27) / 2 + 13
        for ln in lines:
            d.text((cx, ty), ln, font=f_b, fill="black", anchor="mm"); ty += 27
    for s, t, label, wps in E:
        ks, ts = N[s], N[t]
        if wps:
            # leave source: left (towards x<cx) or right/top
            if wps[0][0] < ks[2] - ks[4] / 2: p1 = port(s, "left")
            elif wps[0][0] > ks[2] + ks[4] / 2: p1 = port(s, "right")
            else: p1 = port(s, "top")
            last = wps[-1]
            if last[0] < ts[2] - ts[4] / 2: p2 = port(t, "left")
            elif last[0] > ts[2] + ts[4] / 2: p2 = port(t, "right")
            else: p2 = port(t, "top")
            if wps[0][1] < ks[3] - ks[5] / 2: p1 = port(s, "top")
            # make orthogonal path
            pts = [p1]
            cur = p1
            for wp in wps:
                if cur[1] != wp[1] and cur[0] != wp[0]:
                    pts.append((wp[0], cur[1]))
                pts.append(wp); cur = wp
            if cur[0] != p2[0] and cur[1] != p2[1]:
                pts.append((cur[0], p2[1]))
            pts.append(p2)
        else:
            if abs(ts[2] - ks[2]) < 5: p1, p2 = port(s, "bottom"), port(t, "top"); pts = [p1, p2]
            elif ts[2] > ks[2]: p1, p2 = port(s, "right"), port(t, "left"); pts = [p1, p2]
            else: p1, p2 = port(s, "left"), port(t, "right"); pts = [p1, p2]
        poly_line(d, pts, width=3)
        arrow_head(d, pts[-2], pts[-1], size=18)
        if label:
            lx, ly = pts[0]
            if abs(pts[1][0] - pts[0][0]) < 5: d.text((lx + 14, ly + 8), label, font=f_s, fill="#8a1c1c")
            elif pts[1][0] > pts[0][0]: d.text((lx + 12, ly - 32), label, font=f_s, fill="#8a1c1c")
            else: d.text((lx - 50, ly - 32), label, font=f_s, fill="#8a1c1c")
    # legend
    ly = H - 70
    d.rounded_rectangle([60, ly - 18, 160, ly + 18], radius=18, outline="black", width=2, fill="#e8f0fe"); d.text((175, ly - 12), "start / end", font=f_b, fill="black")
    d.rectangle([340, ly - 18, 440, ly + 18], outline="black", width=2); d.text((455, ly - 12), "process", font=f_b, fill="black")
    d.polygon([(640, ly - 22), (690, ly), (640, ly + 22), (590, ly)], outline="black", width=2, fill="#f8e5e5"); d.text((705, ly - 12), "decision", font=f_b, fill="black")
    d.polygon([(850, ly - 18), (950, ly - 18), (935, ly + 18), (835, ly + 18)], outline="black", width=2, fill="#fff2cc"); d.text((965, ly - 12), "input / output", font=f_b, fill="black")
    d.text((1200, ly - 12), "Numbers 1-11 = required flowchart elements (assignment §6.2 B, SDD template §6.2)", font=f_b, fill="black")
    png = f"{OUT}/scheduling-flowchart-v{version}.png"
    img.save(png, dpi=(220, 220))
    # draw.io
    S = 0.5
    cells = ['<mxCell id="0"/>', '<mxCell id="1" parent="0"/>']
    styles = {"term": "ellipse;whiteSpace=wrap;html=1;fillColor=#e8f0fe;", "proc": "rounded=0;whiteSpace=wrap;html=1;",
              "dec": "rhombus;whiteSpace=wrap;html=1;fillColor=#f8e5e5;", "io": "shape=parallelogram;perimeter=parallelogramPerimeter;whiteSpace=wrap;html=1;fillColor=#fff2cc;"}
    for n, (kind, text, cx, cy, w, h) in N.items():
        cells.append(f'<mxCell id="{n}" value="{html.escape(text).replace(chr(10), "&lt;br&gt;")}" style="{styles[kind]}" vertex="1" parent="1"><mxGeometry x="{(cx-w/2)*S:.0f}" y="{(cy-h/2)*S:.0f}" width="{w*S:.0f}" height="{h*S:.0f}" as="geometry"/></mxCell>')
    for i, (s, t, label, wps) in enumerate(E):
        pts = "".join(f'<mxPoint x="{x*S:.0f}" y="{y*S:.0f}"/>' for x, y in wps)
        geo = f'<mxGeometry relative="1" as="geometry"><Array as="points">{pts}</Array></mxGeometry>' if wps else '<mxGeometry relative="1" as="geometry"/>'
        cells.append(f'<mxCell id="f{i}" value="{html.escape(label)}" style="edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;endArrow=block;endFill=1;" edge="1" parent="1" source="{s}" target="{t}">{geo}</mxCell>')
    xml = ('<mxfile host="make_diagrams.py"><diagram name="Scheduling flowchart">'
           f'<mxGraphModel dx="1000" dy="800" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="{int(W*S)+100}" pageHeight="{int(H*S)+100}">'
           '<root>' + "".join(cells) + '</root></mxGraphModel></diagram></mxfile>')
    with open(f"{OUT}/scheduling-flowchart-v{version}.drawio", "w") as f:
        f.write(xml)
    print(f"flowchart v{version}: {png} ({W}x{H}), {len(N)} nodes, {len(E)} arrows")

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    versions = [int(a) for a in sys.argv[1:]] or [1, 2, 3]
    for v in versions:
        build_class_diagram(v)
        build_flowchart(v)
