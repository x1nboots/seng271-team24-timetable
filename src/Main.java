/**
 * Entry point of the Department Course Timetable Management System.
 * Creates the console menu and starts it. An optional program argument names the data folder (default: data).
 */
public class Main {

    public static void main(String[] args) {
        System.out.println("Department Course Timetable Management System - Team 24 (Code v4)");
        String dataFolder = args.length > 0 ? args[0] : "data";
        ConsoleMenu menu = new ConsoleMenu(dataFolder);
        menu.run();
    }
}
