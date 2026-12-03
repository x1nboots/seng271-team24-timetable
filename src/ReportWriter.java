import java.util.ArrayList;
import java.util.List;

/**
 * Produces the outputs (Sections 3.10 and 3.11): the weekly grid of a year group (Screen 4),
 * session lists, the unscheduled report (Screen 5) and the classroom request e-mail draft
 * (Screen 7), on screen and as files in output/.
 * Code v4 implements the screen views; file writing is planned for Code v6.
 */
public class ReportWriter {

    public static final String OUTPUT_FOLDER = "output";

    /** Prints the weekly timetable of one year group as a day x hour grid, then the session details. */
    public void printTimetable(Timetable timetable, int year) {
        System.out.println("=== WEEKLY TIMETABLE - YEAR " + year + " ===");
        String line = "+-------------+" + "----------------+".repeat(Day.values().length);
        System.out.println(line);
        System.out.printf("| %-11s |", "Time");
        for (Day day : Day.values()) {
            System.out.printf(" %-14s |", day.name().charAt(0) + day.name().substring(1).toLowerCase());
        }
        System.out.println();
        System.out.println(line);
        for (int hour = TimeSlot.WORK_START; hour < TimeSlot.WORK_END; hour++) {
            System.out.printf("| %02d:00-%02d:00 |", hour, hour + 1);
            for (Day day : Day.values()) {
                Session s = timetable.getSessionAt(year, day, hour);
                System.out.printf(" %-14s |", s == null ? "" : s.getId() + " " + s.getAssignedRoom().getId());
            }
            System.out.println();
        }
        System.out.println(line);
        System.out.println("T = Theory, L = Laboratory");
        System.out.println();
        System.out.println("Session details:");
        List<Session> sessions = timetable.getSessionsForYear(year);
        if (sessions.isEmpty()) {
            System.out.println("  (no scheduled sessions)");
        }
        for (Session s : sessions) {
            printSessionLine(s);
        }
        for (UnscheduledSession u : timetable.getUnscheduledSessions()) {
            if (u.getSession().getCourse().getYear() == year) {
                System.out.println("Not scheduled for Year " + year + ": " + u.getSession().getId()
                        + " (" + u.getSession().getLength() + " h) -> see option 5");
            }
        }
    }

    /** Prints every scheduled session with code, title, instructor, day/time and room (Section 3.11). */
    public void printAllScheduled(Timetable timetable) {
        System.out.println("=== ALL SCHEDULED SESSIONS ===");
        List<Session> sessions = timetable.getScheduledSessions();
        if (sessions.isEmpty()) {
            System.out.println("  (no scheduled sessions)");
        }
        for (Session s : sessions) {
            printSessionLine(s);
        }
    }

    /** Prints the unscheduled sessions with problem type and reason (Screen 5). */
    public void printUnscheduled(Timetable timetable) {
        System.out.println("=== UNSCHEDULED SESSIONS ===");
        List<UnscheduledSession> list = timetable.getUnscheduledSessions();
        if (list.isEmpty()) {
            System.out.println("  (none)");
            return;
        }
        System.out.printf(" # %-10s %-6s %-5s %-8s  %-12s %s%n", "Session", "Year", "Hours", "Students", "Problem type", "Reason");
        int n = 1;
        List<String> noRoom = new ArrayList<>();
        List<String> constraint = new ArrayList<>();
        for (UnscheduledSession u : list) {
            Session s = u.getSession();
            System.out.printf("%2d %-10s %-6d %-5d %-8d  %-12s %s%n", n, s.getId(),
                    s.getCourse().getYear(), s.getLength(), s.getCourse().getStudents(),
                    u.getProblemType().getLabel(), u.getReason());
            if (u.getProblemType() == ProblemType.NO_ROOM) {
                noRoom.add(String.valueOf(n));
            } else {
                constraint.add(String.valueOf(n));
            }
            n++;
        }
        System.out.println();
        if (!noRoom.isEmpty()) {
            System.out.println("-> Session(s) " + String.join(", ", noRoom)
                    + " can be solved with a classroom request (option 7, planned for Code v6).");
        }
        if (!constraint.isEmpty()) {
            System.out.println("-> Session(s) " + String.join(", ", constraint)
                    + " must be resolved by the coordinator (change the request, the instructor's availability or the data).");
        }
    }

    /** Prints the soft-constraint warnings (Screen 5). */
    public void printWarnings(Timetable timetable) {
        System.out.println("=== SOFT-CONSTRAINT WARNINGS ===");
        List<String> warnings = timetable.getWarnings();
        if (warnings.isEmpty()) {
            System.out.println("  (none)");
        }
        for (String w : warnings) {
            System.out.println("- " + w);
        }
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

    /** Saves the weekly timetable of one year group to output/timetable_year<N>.txt. Planned for Code v6. */
    public boolean writeTimetable(Timetable timetable, int year, String path) {
        return false; // planned for Code v6
    }

    /** Saves the unscheduled sessions report to output/unscheduled_sessions.txt. Planned for Code v6. */
    public boolean writeUnscheduledReport(Timetable timetable, String path) {
        return false; // planned for Code v6
    }

    /** Writes any text (e.g. an e-mail draft) to a file in output/. Planned for Code v6. */
    public boolean saveText(String text, String path) {
        return false; // planned for Code v6
    }

    private void printSessionLine(Session s) {
        Course c = s.getCourse();
        System.out.printf("  %-10s %-37s %-6s %-16s %s%n", s.getId(), c.getTitle(), c.getInstructorId(),
                s.getAssignedSlot(), s.getAssignedRoom().getId());
    }
}
