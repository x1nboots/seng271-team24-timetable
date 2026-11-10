/** Kind of room a session needs or a room offers. */
public enum RoomType {
    CLASSROOM, LABORATORY;

    /** Converts text such as "classroom", "lab" or "LABORATORY" to a RoomType; null if unknown. */
    public static RoomType fromText(String text) {
        if (text == null) {
            return null;
        }
        String t = text.trim().toUpperCase();
        if (t.equals("CLASSROOM") || t.equals("CLASS") || t.equals("C")) {
            return CLASSROOM;
        }
        if (t.equals("LABORATORY") || t.equals("LAB") || t.equals("L")) {
            return LABORATORY;
        }
        return null;
    }
}
