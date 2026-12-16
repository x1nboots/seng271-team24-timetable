import java.util.ArrayList;
import java.util.List;

/**
 * Checks the hard constraints HC-01 to HC-09 for one candidate assignment
 * (session + time slot + room). Each method returns null when the constraint
 * holds, otherwise the message shown to the user (SRS Section 4.1). The same
 * checks are used by the Scheduler and, from Code v5 on, by manual modifications.
 */
public class ConstraintChecker {

    /** Runs every hard-constraint check and collects the violation messages (empty list = valid). */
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
        String instructorId = session.getCourse().getInstructorId();
        for (Session other : timetable.getSessionsForInstructor(instructorId)) {
            if (other != session && other.getAssignedSlot().overlaps(slot)) {
                return "HC-01 Instructor conflict: " + instructorId + " already teaches " + other.getId()
                        + " on " + other.getAssignedSlot();
            }
        }
        return null;
    }

    /** HC-02: the room must not host another session in the same slot. */
    public String checkRoomConflict(Room room, TimeSlot slot, Timetable timetable) {
        for (Session other : timetable.getSessionsForRoom(room.getId())) {
            if (other.getAssignedSlot().overlaps(slot)) {
                return "HC-02 Room conflict: " + room.getId() + " is used by " + other.getId()
                        + " on " + other.getAssignedSlot();
            }
        }
        return null;
    }

    /** HC-03: two sessions of the same year group must not overlap. */
    public String checkYearGroupConflict(Session session, TimeSlot slot, Timetable timetable) {
        int year = session.getCourse().getYear();
        for (Session other : timetable.getSessionsForYear(year)) {
            if (other != session && other.getAssignedSlot().overlaps(slot)) {
                return "HC-03 Year-group conflict: Year " + year + " already has " + other.getId()
                        + " on " + other.getAssignedSlot();
            }
        }
        return null;
    }

    /** HC-04: the slot must lie inside Monday-Friday, 09:00-17:00. */
    public String checkWorkingHours(TimeSlot slot) {
        if (!slot.isWithinWorkingHours()) {
            return "HC-04 Working hours: " + slot + " is outside Mon-Fri 09:00-17:00";
        }
        return null;
    }

    /** HC-05: the room must have enough seats for the course. */
    public String checkRoomCapacity(Session session, Room room) {
        int students = session.getCourse().getStudents();
        if (room.getCapacity() < students) {
            return "HC-05 Room capacity: " + room.getId() + " holds " + room.getCapacity() + ", "
                    + students + " students expected";
        }
        return null;
    }

    /** HC-06: the room type must match the session (classroom / laboratory). */
    public String checkRoomType(Session session, Room room) {
        if (room.getType() != session.getRequiredRoomType()) {
            return "HC-06 Room type: " + room.getId() + " is a " + room.getType()
                    + ", session requires " + session.getRequiredRoomType();
        }
        return null;
    }

    /** HC-07: the instructor must be available in the slot (unavailable periods of the instructors file and requests). */
    public String checkInstructorAvailability(Session session, TimeSlot slot, DataStore store) {
        Instructor instructor = store.getInstructor(session.getCourse().getInstructorId());
        if (instructor == null) {
            return null;    // the loader only accepts courses with an existing instructor
        }
        if (instructor.isAvailable(slot)) {
            return null;
        }
        return "HC-07 Instructor availability: " + instructor.getName() + " (" + instructor.getId()
                + ") is unavailable on " + overlapping(instructor.getUnavailableSlots(), slot);
    }

    /** HC-08: a session with a mandatory fixed-time request may only be placed exactly at that time. */
    public String checkFixedTime(Session session, TimeSlot slot, DataStore store) {
        for (SpecialRequest r : store.getRequests()) {
            if (r.getType() == RequestType.FIXED_TIME && r.isMandatory() && r.appliesTo(session)) {
                TimeSlot wanted = r.getSlot();
                if (wanted.getDay() != slot.getDay() || wanted.getStartHour() != slot.getStartHour()
                        || wanted.getLength() != slot.getLength()) {
                    return "HC-08 Fixed time: " + session.getId() + " must be on " + wanted;
                }
            }
        }
        return null;
    }

    /** HC-09: the room must be available in the slot. */
    public String checkRoomAvailability(Room room, TimeSlot slot) {
        if (room.isAvailable(slot)) {
            return null;
        }
        return "HC-09 Room availability: " + room.getId() + " is unavailable on " + overlapping(room.getUnavailableSlots(), slot);
    }

    /** The first of the unavailable periods that overlaps the slot (used for the HC-07 / HC-09 message). */
    private static TimeSlot overlapping(List<TimeSlot> unavailable, TimeSlot slot) {
        for (TimeSlot busy : unavailable) {
            if (busy.overlaps(slot)) {
                return busy;
            }
        }
        return null;
    }

    private void addIfViolated(List<String> violations, String message) {
        if (message != null) {
            violations.add(message);
        }
    }
}
