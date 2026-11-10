/** Kinds of special scheduling requests read from data/constraints.txt. */
public enum RequestType {
    FIXED_TIME,                 // course must be at a given day and time (HC-08)
    SPECIFIC_ROOM,              // course must use a given room
    INSTRUCTOR_UNAVAILABLE_DAY, // instructor cannot teach on a given day (HC-07)
    LAB_BEFORE_THEORY           // laboratory may precede theory (relaxes SC-01)
}
