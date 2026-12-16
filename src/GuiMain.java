import javax.swing.SwingUtilities;

/**
 * Entry point of the graphical user interface (Java Swing, no external libraries).
 * Creates the main window on the Swing event thread. An optional program argument names
 * the data folder (default: data), exactly like Main for the console interface.
 */
public class GuiMain {

    public static void main(String[] args) {
        String dataFolder = args.length > 0 ? args[0] : "data";
        SwingUtilities.invokeLater(() -> new MainWindow(dataFolder).setVisible(true));
    }
}
