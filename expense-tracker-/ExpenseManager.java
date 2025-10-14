import java.util.ArrayList;
import java.util.List;

public class ExpenseManager{

    private List<Expense> expenses;

    public ExpenseManager(){

        expenses = new ArrayList<>();
    }
    public void addExpense(Expense expense) {
        expenses.add(expense);
        System.out.println("Expense added successfully!!");
    }


    public void viewExpenses(){
        if (expenses.isEmpty()) {
            System.out.println("There has been no expense recorded");
        } else {
            for (Expense exp : expenses) {
                System.out.println(exp);
            }
        }
    }


}

