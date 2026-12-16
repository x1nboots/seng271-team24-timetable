import java.io.ByteArrayOutputStream;
import java.io.PrintStream;
import java.nio.charset.StandardCharsets;

/**
 * Runs an action and returns everything it printed to System.out as a String.
 * The Scheduler and the ReportWriter report their results by printing (Screens 2, 3 and 5);
 * the Swing GUI uses this class to show exactly the same text in a window instead of
 * duplicating the output code. The text is still written to the real console afterwards.
 */
public final class ConsoleCapture {

    private ConsoleCapture() {
        // utility class, not instantiated
    }

    /** Executes the action while System.out is redirected into a buffer; returns the captured text. */
    public static String capture(Runnable action) {
        PrintStream original = System.out;
        ByteArrayOutputStream buffer = new ByteArrayOutputStream();
        PrintStream capturing = new PrintStream(buffer, true, StandardCharsets.UTF_8);
        System.setOut(capturing);
        try {
            action.run();
        } finally {
            System.setOut(original);
            capturing.flush();
        }
        String text = buffer.toString(StandardCharsets.UTF_8);
        original.print(text);       // the terminal that started the GUI still shows the output
        return text;
    }
}
