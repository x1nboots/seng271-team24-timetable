/**
 * One special scheduling request (Section 3.6) from data/constraints.txt, e.g.
 * "SENG301-T must be on Wednesday 13:00-16:00" (FIXED_TIME, mandatory).
 */
public class SpecialRequest {

    private final RequestType type;
    private final String courseCode;
    private final SessionType sessionType;  // T or L; null = applies to the whole course
    private final boolean mandatory;        // mandatory = treated as a hard constraint (HC-08)
    private final TimeSlot slot;            // FIXED_TIME and INSTRUCTOR_UNAVAILABLE_DAY (may be null)
    private final String roomId;            // SPECIFIC_ROOM (may be null)

    public SpecialRequest(RequestType type, String courseCode, SessionType sessionType,
                          boolean mandatory, TimeSlot slot, String roomId) {
        this.type = type;
        this.courseCode = courseCode;
        this.sessionType = sessionType;
        this.mandatory = mandatory;
        this.slot = slot;
        this.roomId = roomId;
    }

    public RequestType getType() {
        return type;
    }

    public String getCourseCode() {
        return courseCode;
    }

    public SessionType getSessionType() {
        return sessionType;
    }

    public boolean isMandatory() {
        return mandatory;
    }

    public TimeSlot getSlot() {
        return slot;
    }

    public String getRoomId() {
        return roomId;
    }

    /** True if this request concerns the given session (course code and, if given, block type). */
    public boolean appliesTo(Session session) {
        return session.getCourse().getCode().equals(courseCode)
                && (sessionType == null || sessionType == session.getType());
    }

    @Override
    public String toString() {
        return courseCode + (sessionType != null ? "-" + sessionType.getSuffix() : "") + " " + type
                + (mandatory ? " (mandatory)" : " (preferred)")
                + (slot != null ? " " + slot : "") + (roomId != null ? " room " + roomId : "");
    }
}
