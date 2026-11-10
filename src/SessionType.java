/** A course is split into a theory block (T) and a laboratory block (L). */
public enum SessionType {
    THEORY("T"), LABORATORY("L");

    private final String suffix;

    SessionType(String suffix) {
        this.suffix = suffix;
    }

    /** Suffix used in session ids, e.g. SENG201-T. */
    public String getSuffix() {
        return suffix;
    }
}
