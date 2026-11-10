/**
 * A block of consecutive one-hour slots on one day,
 * e.g. Wednesday 13:00-16:00 = (WEDNESDAY, 13, 3).
 */
public class TimeSlot {

    public static final int WORK_START = 9;   // 09:00
    public static final int WORK_END = 17;    // 17:00

    private final Day day;
    private final int startHour;
    private final int length;   // number of one-hour slots

    public TimeSlot(Day day, int startHour, int length) {
        this.day = day;
        this.startHour = startHour;
        this.length = length;
    }

    public Day getDay() {
        return day;
    }

    public int getStartHour() {
        return startHour;
    }

    public int getLength() {
        return length;
    }

    public int getEndHour() {
        return startHour + length;
    }

    /** True if both slots are on the same day and share at least one hour. */
    public boolean overlaps(TimeSlot other) {
        if (other == null || day != other.day) {
            return false;
        }
        return startHour < other.getEndHour() && other.startHour < getEndHour();
    }

    /** HC-04: true if the whole block lies inside 09:00-17:00. */
    public boolean isWithinWorkingHours() {
        return startHour >= WORK_START && getEndHour() <= WORK_END && length > 0;
    }

    @Override
    public String toString() {
        return day.getShortName() + " " + String.format("%02d:00-%02d:00", startHour, getEndHour());
    }
}
