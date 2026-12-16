import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;

/**
 * Produces the outputs (Sections 3.10 and 3.11): the weekly grid of a year group (Screen 4),
 * session lists, the unscheduled report with the warnings (Screen 5) and the classroom request
 * e-mail draft (Screen 7). Every report is built as one text by a build method; the print methods
 * show that text on the console (and, through ConsoleCapture, in the GUI) and the write methods
 * save the same text as a file in output/ (option 8, FR-25, FR-26, FR-34). The texts of Screen 2
 * (load summary) and the Screen 3 summary box are produced here as well, so that the console menu
 * and the Swing GUI show exactly the same output.
 */
public class ReportWriter {

    public static final String OUTPUT_FOLDER = "output";

    /**
     * Prints the result of loading the input files (Screen 2): one line per file with the number of
     * loaded records, the warnings of the loader and a closing summary line.
     * @param ok the return value of DataLoader.loadAll (false = a file is missing)
     */
    public void printLoadSummary(DataStore store, List<String> warnings, String folder, boolean ok) {
        int mandatory = 0;
        int preferred = 0;
        for (SpecialRequest r : store.getRequests()) {
            if (r.isMandatory()) {
                mandatory++;
            } else {
                preferred++;
            }
        }
        System.out.println("Reading " + folder + "/courses.csv ........ " + store.getCourses().size() + " courses loaded");
        System.out.println("Reading " + folder + "/instructors.txt .... " + store.getInstructors().size() + " instructors loaded");
        System.out.println("Reading " + folder + "/rooms.csv .......... " + store.getRooms().size() + " rooms loaded");
        System.out.println("Reading " + folder + "/constraints.txt .... " + store.getRequests().size()
                + " requests loaded (" + mandatory + " mandatory, " + preferred + " preferred)");
        if (!warnings.isEmpty()) {
            System.out.println("\nWARNINGS:");
            for (String warning : warnings) {
                System.out.println("  " + warning);
            }
        }
        System.out.println();
        if (ok) {
            System.out.println("Data loaded with " + warnings.size() + " warnings.");
        } else {
            System.out.println("Input data not loaded: a file is missing (see above). Fix the files in "
                    + folder + "/ and use option 1 again.");
        }
    }

    /** Prints the summary box at the end of the automatic generation (Screen 3). */
    public void printGenerationSummary(Timetable timetable) {
        int scheduled = timetable.getScheduledSessions().size();
        int unscheduled = timetable.getUnscheduledSessions().size();
        System.out.println();
        System.out.println("--------------------------------------------------");
        System.out.println("SUMMARY Total sessions: " + (scheduled + unscheduled) + " | Scheduled: " + scheduled
                + " | Unscheduled: " + unscheduled + " | Warnings: " + timetable.getWarnings().size());
        System.out.println("--------------------------------------------------");
    }

    // ---------------------------------------------------------------- Screen 4: weekly timetable

    /** Prints the weekly timetable of one year group as a day x hour grid, then the session details. */
    public void printTimetable(Timetable timetable, int year) {
        System.out.print(buildTimetable(timetable, year));
    }

    /** Saves the weekly timetable of one year group, e.g. to output/timetable_year2.txt (FR-26). */
    public boolean writeTimetable(Timetable timetable, int year, String path) {
        return saveText(buildTimetable(timetable, year), path);
    }

    /** The text of Screen 4: grid, legend, session details and the unscheduled sessions of the year. */
    public String buildTimetable(Timetable timetable, int year) {
        StringBuilder sb = new StringBuilder();
        sb.append("=== WEEKLY TIMETABLE - YEAR ").append(year).append(" ===\n");
        String line = "+-------------+" + "----------------+".repeat(Day.values().length);
        sb.append(line).append('\n');
        sb.append(String.format("| %-11s |", "Time"));
        for (Day day : Day.values()) {
            sb.append(String.format(" %-14s |", day.getFullName()));
        }
        sb.append('\n').append(line).append('\n');
        for (int hour = TimeSlot.WORK_START; hour < TimeSlot.WORK_END; hour++) {
            sb.append(String.format("| %02d:00-%02d:00 |", hour, hour + 1));
            for (Day day : Day.values()) {
                Session s = timetable.getSessionAt(year, day, hour);
                sb.append(String.format(" %-14s |", s == null ? "" : s.getId() + " " + s.getAssignedRoom().getId()));
            }
            sb.append('\n');
        }
        sb.append(line).append('\n');
        sb.append("T = Theory, L = Laboratory\n\n");
        sb.append("Session details:\n");
        List<Session> sessions = timetable.getSessionsForYear(year);
        if (sessions.isEmpty()) {
            sb.append("  (no scheduled sessions)\n");
        }
        for (Session s : sessions) {
            sb.append(sessionLine(s));
        }
        for (UnscheduledSession u : timetable.getUnscheduledSessions()) {
            if (u.getSession().getCourse().getYear() == year) {
                sb.append("Not scheduled for Year ").append(year).append(": ").append(u.getSession().getId())
                  .append(" (").append(u.getSession().getLength()).append(" h) -> see option 5\n");
            }
        }
        return sb.toString();
    }

    // ---------------------------------------------------------------- option 4: all scheduled sessions

    /** Prints every scheduled session with code, title, instructor, day/time and room (Section 3.11). */
    public void printAllScheduled(Timetable timetable) {
        System.out.print(buildAllScheduled(timetable));
    }

    /** Saves the list of all scheduled sessions, e.g. to output/timetable_all.txt. */
    public boolean writeAllScheduled(Timetable timetable, String path) {
        return saveText(buildAllScheduled(timetable), path);
    }

    public String buildAllScheduled(Timetable timetable) {
        StringBuilder sb = new StringBuilder("=== ALL SCHEDULED SESSIONS ===\n");
        List<Session> sessions = timetable.getScheduledSessions();
        if (sessions.isEmpty()) {
            sb.append("  (no scheduled sessions)\n");
        }
        for (Session s : sessions) {
            sb.append(sessionLine(s));
        }
        return sb.toString();
    }

    // ---------------------------------------------------------------- Screen 5: unscheduled sessions and warnings

    /** Prints the unscheduled sessions with problem type and reason (Screen 5). */
    public void printUnscheduled(Timetable timetable) {
        System.out.print(buildUnscheduled(timetable));
    }

    /** Prints the soft-constraint warnings (Screen 5). */
    public void printWarnings(Timetable timetable) {
        System.out.print(buildWarnings(timetable));
    }

    /** Saves the unscheduled sessions and the warnings, e.g. to output/unscheduled_sessions.txt (FR-34). */
    public boolean writeUnscheduledReport(Timetable timetable, String path) {
        return saveText(buildUnscheduled(timetable) + "\n" + buildWarnings(timetable), path);
    }

    public String buildUnscheduled(Timetable timetable) {
        StringBuilder sb = new StringBuilder("=== UNSCHEDULED SESSIONS ===\n");
        List<UnscheduledSession> list = timetable.getUnscheduledSessions();
        if (list.isEmpty()) {
            sb.append("  (none)\n");
            return sb.toString();
        }
        sb.append(String.format(" # %-10s %-6s %-5s %-8s  %-12s %s%n", "Session", "Year", "Hours", "Students", "Problem type", "Reason"));
        int n = 1;
        List<String> noRoom = new ArrayList<>();
        List<String> constraint = new ArrayList<>();
        for (UnscheduledSession u : list) {
            Session s = u.getSession();
            sb.append(String.format("%2d %-10s %-6d %-5d %-8d  %-12s %s%n", n, s.getId(),
                    s.getCourse().getYear(), s.getLength(), s.getCourse().getStudents(),
                    u.getProblemType().getLabel(), u.getReason()));
            if (u.getProblemType() == ProblemType.NO_ROOM) {
                noRoom.add(String.valueOf(n));
            } else {
                constraint.add(String.valueOf(n));
            }
            n++;
        }
        sb.append('\n');
        if (!noRoom.isEmpty()) {
            sb.append("-> Session(s) ").append(String.join(", ", noRoom))
              .append(" can be solved with a classroom request (option 7).\n");
        }
        if (!constraint.isEmpty()) {
            sb.append("-> Session(s) ").append(String.join(", ", constraint))
              .append(" must be resolved by the coordinator (option 6, change the request, the instructor's availability or the data).\n");
        }
        return sb.toString();
    }

    public String buildWarnings(Timetable timetable) {
        StringBuilder sb = new StringBuilder("=== SOFT-CONSTRAINT WARNINGS ===\n");
        List<String> warnings = timetable.getWarnings();
        if (warnings.isEmpty()) {
            sb.append("  (none)\n");
        }
        for (String w : warnings) {
            sb.append("- ").append(w).append('\n');
        }
        return sb.toString();
    }

    // ---------------------------------------------------------------- Screen 7: classroom request

    /** One line of the Screen 7 selection list, e.g. "SENG201-L (Year 2, 55 students, Laboratory, 2 h)". */
    public String noRoomSummary(Session session) {
        Course c = session.getCourse();
        String type = session.getRequiredRoomType() == RoomType.LABORATORY ? "Laboratory" : "Classroom";
        return session.getId() + " (Year " + c.getYear() + ", " + c.getStudents() + " students, " + type
                + ", " + session.getLength() + " h)";
    }

    /** Builds the text of the classroom request e-mail for a NO ROOM session (Screen 7). */
    public String buildClassroomRequestEmail(Session session, TimeSlot suggestedTime) {
        Course c = session.getCourse();
        String type = session.getRequiredRoomType() == RoomType.LABORATORY ? "Computer Laboratory" : "Classroom";
        StringBuilder sb = new StringBuilder();
        sb.append("Subject: Classroom Request - ").append(c.getCode()).append("\n\n");
        sb.append("Dear Student Affairs Office,\n\n");
        sb.append("We are preparing the department course timetable for the upcoming semester.\n");
        sb.append("A suitable classroom could not be assigned for the following session:\n\n");
        sb.append("Course: ").append(c.getCode()).append(" - ").append(c.getTitle())
          .append(" (").append(session.getType() == SessionType.LABORATORY ? "Laboratory" : "Theory").append(")\n");
        sb.append("Number of Students: ").append(c.getStudents()).append("\n");
        sb.append("Required Room Type: ").append(type).append("\n");
        sb.append("Preferred Time: ").append(suggestedTime == null ? "to be agreed" : suggestedTime.toString()).append("\n\n");
        sb.append("We kindly request your assistance in identifying an available room\n");
        sb.append("that meets these requirements.\n\n");
        sb.append("Best regards,\nDepartment Timetable Coordinator\n");
        return sb.toString();
    }

    /** File name of the e-mail draft of a course: output/classroom_request_SENG201.txt (FR-25). */
    public String classroomRequestPath(Session session) {
        return OUTPUT_FOLDER + "/classroom_request_" + session.getCourse().getCode() + ".txt";
    }

    // ---------------------------------------------------------------- files

    /** Writes any text (a report or an e-mail draft) to a file; the folder is created if needed. */
    public boolean saveText(String text, String path) {
        try {
            Path file = Path.of(path);
            if (file.getParent() != null) {
                Files.createDirectories(file.getParent());
            }
            Files.writeString(file, text, StandardCharsets.UTF_8);
            return true;
        } catch (IOException e) {
            System.out.println("Could not write " + path + ": " + e.getMessage());
            return false;
        }
    }

    /**
     * Option 8 (FR-26, FR-34): saves the four year-group timetables, the list of all scheduled
     * sessions and the unscheduled report into output/. Returns the paths that were written.
     */
    public List<String> saveAll(Timetable timetable) {
        List<String> written = new ArrayList<>();
        for (int year = 1; year <= 4; year++) {
            String path = OUTPUT_FOLDER + "/timetable_year" + year + ".txt";
            if (writeTimetable(timetable, year, path)) {
                written.add(path);
            }
        }
        if (writeAllScheduled(timetable, OUTPUT_FOLDER + "/timetable_all.txt")) {
            written.add(OUTPUT_FOLDER + "/timetable_all.txt");
        }
        if (writeUnscheduledReport(timetable, OUTPUT_FOLDER + "/unscheduled_sessions.txt")) {
            written.add(OUTPUT_FOLDER + "/unscheduled_sessions.txt");
        }
        return written;
    }

    private String sessionLine(Session s) {
        Course c = s.getCourse();
        return String.format("  %-10s %-37s %-6s %-16s %s%n", s.getId(), c.getTitle(), c.getInstructorId(),
                s.getAssignedSlot(), s.getAssignedRoom().getId());
    }
}
