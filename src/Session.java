/**
 * One theory or laboratory block of a course, e.g. SENG201-T.
 * A session is either unassigned or assigned to exactly one time slot and one room.
 */
public class Session {

    private final Course course;
    private final SessionType type;
    private final int length;                 // hours, placed in consecutive slots
    private final RoomType requiredRoomType;
    private TimeSlot assignedSlot;
    private Room assignedRoom;

    public Session(Course course, SessionType type, int length, RoomType requiredRoomType) {
        this.course = course;
        this.type = type;
        this.length = length;
        this.requiredRoomType = requiredRoomType;
    }

    /** Session id in the form COURSECODE-T or COURSECODE-L. */
    public String getId() {
        return course.getCode() + "-" + type.getSuffix();
    }

    public Course getCourse() {
        return course;
    }

    public SessionType getType() {
        return type;
    }

    public int getLength() {
        return length;
    }

    public RoomType getRequiredRoomType() {
        return requiredRoomType;
    }

    public TimeSlot getAssignedSlot() {
        return assignedSlot;
    }

    public Room getAssignedRoom() {
        return assignedRoom;
    }

    public boolean isScheduled() {
        return assignedSlot != null && assignedRoom != null;
    }

    /** Records a successful assignment. */
    public void assign(TimeSlot slot, Room room) {
        this.assignedSlot = slot;
        this.assignedRoom = room;
    }

    /** Removes the assignment (used when a session is moved or rescheduled). */
    public void clearAssignment() {
        this.assignedSlot = null;
        this.assignedRoom = null;
    }

    @Override
    public String toString() {
        String where = isScheduled() ? assignedSlot + " in " + assignedRoom.getId() : "unassigned";
        return getId() + " (" + length + "h, " + where + ")";
    }
}
