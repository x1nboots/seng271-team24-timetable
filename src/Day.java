/** Working days of the timetable (Monday to Friday). */
public enum Day {
    MONDAY("Mon"), TUESDAY("Tue"), WEDNESDAY("Wed"), THURSDAY("Thu"), FRIDAY("Fri");

    private final String shortName;

    Day(String shortName) {
        this.shortName = shortName;
    }

    public String getShortName() {
        return shortName;
    }

    /** Converts text such as "Monday", "MON" or "mon" to a Day; returns null if unknown. */
    public static Day fromText(String text) {
        if (text == null) {
            return null;
        }
        String t = text.trim().toUpperCase();
        for (Day d : values()) {
            if (d.name().equals(t) || d.shortName.toUpperCase().equals(t)) {
                return d;
            }
        }
        return null;
    }
}
