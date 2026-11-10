/**
 * Why a session could not be scheduled (Screen 5). Only NO_ROOM problems lead to a
 * classroom request (Section 3.10); CONSTRAINT problems must be solved by the coordinator.
 */
public enum ProblemType {
    NO_ROOM("NO ROOM"), CONSTRAINT("CONSTRAINT");

    private final String label;

    ProblemType(String label) {
        this.label = label;
    }

    public String getLabel() {
        return label;
    }
}
