import java.util.ArrayList;
import java.util.List;

/** One classroom or laboratory; answers whether it can host a given session. */
public class Room {

    private final String id;
    private final RoomType type;
    private final int capacity;
    private final List<TimeSlot> unavailableSlots;   // HC-09

    public Room(String id, RoomType type, int capacity) {
        this.id = id;
        this.type = type;
        this.capacity = capacity;
        this.unavailableSlots = new ArrayList<>();
    }

    public String getId() {
        return id;
    }

    public RoomType getType() {
        return type;
    }

    public int getCapacity() {
        return capacity;
    }

    public List<TimeSlot> getUnavailableSlots() {
        return unavailableSlots;
    }

    public void addUnavailableSlot(TimeSlot slot) {
        unavailableSlots.add(slot);
    }

    /** HC-05 and HC-06: right type and enough seats for the session's course. */
    public boolean isSuitableFor(Session session) {
        return type == session.getRequiredRoomType()
                && capacity >= session.getCourse().getStudents();
    }

    /** HC-09: true if no unavailable slot overlaps the given slot. */
    public boolean isAvailable(TimeSlot slot) {
        for (TimeSlot busy : unavailableSlots) {
            if (busy.overlaps(slot)) {
                return false;
            }
        }
        return true;
    }

    @Override
    public String toString() {
        return id + " (" + type + ", " + capacity + " seats)";
    }
}
