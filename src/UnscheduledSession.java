/** A session that could not be placed, with the kind of problem and the reason shown to the user. */
public class UnscheduledSession {

    private final Session session;
    private final ProblemType problemType;
    private final String reason;

    public UnscheduledSession(Session session, ProblemType problemType, String reason) {
        this.session = session;
        this.problemType = problemType;
        this.reason = reason;
    }

    public Session getSession() {
        return session;
    }

    public ProblemType getProblemType() {
        return problemType;
    }

    public String getReason() {
        return reason;
    }

    @Override
    public String toString() {
        return session.getId() + "  " + problemType.getLabel() + "  " + reason;
    }
}
