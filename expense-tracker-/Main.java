import java.util.Scanner;

public class Main {
public static void main (String[] args){

    Scanner scanner = new Scanner(System.in);
    ExpenseManager manager = new ExpenseManager();



   while (true) {
    
        System.out.println("Expense Tracker Menu: ");
        System.out.println("1. Add Expense ");
        System.out.println("2. View Expences ");
        System.out.println("3. Exit ");
        System.out.println(" Select an option:  ");


        int choice = scanner.nextInt();
        scanner.nextLine();

        if (choice== 1) {
            System.out.println(" Please insert description: ");
            String description = scanner.nextLine();
            System.out.println("Please enter the amount: ");
            double amount = scanner.nextDouble();
            scanner.nextLine();

            manager.addExpense(new Expense(description, amount));
        } else if (choice==2) {
            manager.viewExpenses();
        } else if (choice==3) {
            System.out.println("Goodbye, have a nice day.");
            break;
        } else {
            System.out.println("This choice is not valid, please try again.");
        }


   }
       scanner.close(); 
  }

}