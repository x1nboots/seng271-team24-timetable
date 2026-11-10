import java.util.ArrayList;
import java.util.List;

/**
 * Checks the hard constraints HC-01 to HC-09 for one candidate assignment.
 * Each method returns null when the constraint holds, otherwise the message
 * shown to the user. Code v1 declares the methods; the checks are implemented
 * in Code v3 (conflicts) and Code v5 (availability and requests).
 */
public class ConstraintChecker {

    /** Runs every hard-constraint check and collects the violation messages. */
    public List<String> checkAll(Session session, TimeSlot slot, Room room,
                                 Timetable timetable, DataStore store) {
        List<String> violations = new ArrayList<>();
        addIfViolated(violations, checkInstructorConflict(session, slot, timetable));
        addIfViolated(violations, checkRoomConflict(room, slot, timetable));
        addIfViolated(violations, checkYearGroupConflict(session, slot, timetable));
        addIfViolated(violations, checkWorkingHours(slot));
        addIfViolated(violations, checkRoomCapacity(session, room));
        addIfViolated(violations, checkRoomType(session, room));
        addIfViolated(violations, checkInstructorAvailability(session, slot, store));
        addIfViolated(violations, checkFixedTime(session, slot, store));
        addIfViolated(violations, checkRoomAvailability(room, slot));
        return violations;
    }

    /** HC-01: the instructor must not teach another session in the same slot. */
    public String checkInstructorConflict(Session session, TimeSlot slot, Timetable timetable) {
        return null; // planned for Code v3
    }

    /** HC-02: the room must not host another session in the same slot. */
    public String checkRoomConflict(Room room, TimeSlot slot, Timetable timetable) {
        return null; // planned for Code v3
    }

    /** HC-03: two sessions of the same year group must not overlap. */
    public String checkYearGroupConflict(Session session, TimeSlot slot, Timetable timetable) {
        return null; // planned for Code v3
    }

    /** HC-04: the slot must lie inside Monday-Friday, 09:00-17:00. */
    public String checkWorkingHours(TimeSlot slot) {
        return null; // planned for Code v3
    }

    /** HC-05: the room must have enough seats for the course. */
    public String checkRoomCapacity(Session session, Room room) {
        return null; // planned for Code v3
    }

    /** HC-06: the room type must match the session (classroom / laboratory). */
    public String checkRoomType(Session session, Room room) {
        return null; // planned for Code v3
    }

    /** HC-07: the instructor must be available in the slot. */
    public String checkInstructorAvailability(Session session, TimeSlot slot, DataStore store) {
        return null; // planned for Code v5
    }

    /** HC-08: a mandatory fixed-time request must be respected. */
    public String checkFixedTime(Session session, TimeSlot slot, DataStore store) {
        return null; // planned for Code v5
    }

    /** HC-09: the room must be available in the slot. */
    public String checkRoomAvailability(Room room, TimeSlot slot) {
        return null; // planned for Code v5
    }

    private void addIfViolated(List<String> violations, String message) {
        if (message != null) {
            violations.add(message);
        }
    }
}
