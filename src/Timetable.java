import java.util.ArrayList;
import java.util.List;

/**
 * The result of scheduling: the assigned sessions, the sessions that could not be
 * placed, and the warnings produced on the way (soft constraints). The views per
 * year group, instructor or room are derived from the single list of scheduled sessions.
 */
public class Timetable {

    private final List<Session> scheduledSessions;
    private final List<UnscheduledSession> unscheduledSessions;
    private final List<String> warnings;

    public Timetable() {
        this.scheduledSessions = new ArrayList<>();
        this.unscheduledSessions = new ArrayList<>();
        this.warnings = new ArrayList<>();
    }

    public void addScheduled(Session session) {
        scheduledSessions.add(session);
    }

    public void addUnscheduled(UnscheduledSession unscheduled) {
        unscheduledSessions.add(unscheduled);
    }

    public void addWarning(String warning) {
        warnings.add(warning);
    }

    public List<Session> getScheduledSessions() {
        return scheduledSessions;
    }

    public List<UnscheduledSession> getUnscheduledSessions() {
        return unscheduledSessions;
    }

    public List<String> getWarnings() {
        return warnings;
    }

    /** Sessions of one year group (weekly timetable view, Screen 4). */
    public List<Session> getSessionsForYear(int year) {
        List<Session> result = new ArrayList<>();
        for (Session s : scheduledSessions) {
            if (s.getCourse().getYear() == year) {
                result.add(s);
            }
        }
        return result;
    }

    /** Sessions taught by one instructor. */
    public List<Session> getSessionsForInstructor(String instructorId) {
        List<Session> result = new ArrayList<>();
        for (Session s : scheduledSessions) {
            if (s.getCourse().getInstructorId().equals(instructorId)) {
                result.add(s);
            }
        }
        return result;
    }

    /** Sessions held in one room. */
    public List<Session> getSessionsForRoom(String roomId) {
        List<Session> result = new ArrayList<>();
        for (Session s : scheduledSessions) {
            if (s.getAssignedRoom().getId().equals(roomId)) {
                result.add(s);
            }
        }
        return result;
    }

    /** The session of a year group that covers the given day and hour, or null (one grid cell of Screen 4). */
    public Session getSessionAt(int year, Day day, int hour) {
        for (Session s : getSessionsForYear(year)) {
            TimeSlot slot = s.getAssignedSlot();
            if (slot.getDay() == day && hour >= slot.getStartHour() && hour < slot.getEndHour()) {
                return s;
            }
        }
        return null;
    }

    /** Finds a scheduled session by its id (e.g. SENG203-L), or null. */
    public Session findScheduled(String sessionId) {
        for (Session s : scheduledSessions) {
            if (s.getId().equals(sessionId)) {
                return s;
            }
        }
        return null;
    }

    /** HC-01 helper: true if the instructor has no session overlapping the slot. */
    public boolean isInstructorFree(String instructorId, TimeSlot slot) {
        for (Session s : getSessionsForInstructor(instructorId)) {
            if (s.getAssignedSlot().overlaps(slot)) {
                return false;
            }
        }
        return true;
    }

    /** HC-02 helper: true if the room has no session overlapping the slot. */
    public boolean isRoomFree(String roomId, TimeSlot slot) {
        for (Session s : getSessionsForRoom(roomId)) {
            if (s.getAssignedSlot().overlaps(slot)) {
                return false;
            }
        }
        return true;
    }

    /** HC-03 helper: true if the year group has no session overlapping the slot. */
    public boolean isYearGroupFree(int year, TimeSlot slot) {
        for (Session s : getSessionsForYear(year)) {
            if (s.getAssignedSlot().overlaps(slot)) {
                return false;
            }
        }
        return true;
    }

    /** Removes a session from the timetable (Section 3.9, "remove an assignment"). */
    public void remove(Session session) {
        scheduledSessions.remove(session);
        session.clearAssignment();
    }
}
