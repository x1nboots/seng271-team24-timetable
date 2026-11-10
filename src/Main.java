/**
 * Entry point of the Department Course Timetable Management System.
 * Code v1: creates the console menu and starts it.
 */
public class Main {

    public static void main(String[] args) {
        System.out.println("Department Course Timetable Management System - Team 24 (Code v1)");
        ConsoleMenu menu = new ConsoleMenu();
        menu.run();
    }
}
