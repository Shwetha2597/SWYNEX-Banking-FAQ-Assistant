
from services.account_service import get_account_details
from services.transaction_service import get_transactions
from services.loan_service import get_loans
from services.upi_service import get_demo_upi


def get_millie_response(user_id, question):
    question = question.lower().strip()

    if not question:
        return "Please enter your question."

    account_keywords = [
        "account", "balance", "bank details",
        "account number", "ifsc", "savings"
    ]

    transaction_keywords = [
        "transaction", "payment history",
        "recent payment", "money spent",
        "money received"
    ]

    loan_keywords = [
        "loan", "emi", "outstanding",
        "repayment", "due date", "interest"
    ]

    upi_keywords = [
        "upi", "upi id", "my upi"
    ]

    if any(word in question for word in account_keywords):
        account = get_account_details(user_id)

        if not account:
            return "I couldn't find your demo bank account."

        return (
            "Here are your SWYNEX demo account details:\n\n"
            f"Bank: {account['bank_name']}\n"
            f"Account: {account['account_number_masked']}\n"
            f"Type: {account['account_type']}\n"
            f"IFSC: {account['ifsc_code']}\n"
            f"Available balance: ₹{account['balance']:,.2f}"
        )

    elif any(word in question for word in transaction_keywords):
        transactions = get_transactions(user_id)

        if not transactions:
            return "You don't have any demo transactions yet."

        response = "Your recent transactions:\n\n"

        for item in transactions[:5]:
            sign = "+" if item["transaction_type"] == "Credit" else "-"
            response += (
                f"{item['description']}: "
                f"{sign}₹{item['amount']:,.2f}\n"
            )

        return response

    elif any(word in question for word in loan_keywords):
        loans = get_loans(user_id)

        if not loans:
            return "No demo loan records were found."

        response = "Here are your demo loan details:\n\n"

        for loan in loans:
            response += (
                f"Loan: {loan['loan_type']}\n"
                f"Original amount: ₹{loan['loan_amount']:,.2f}\n"
                f"Outstanding: ₹{loan['outstanding_amount']:,.2f}\n"
                f"Interest rate: {loan['interest_rate']}%\n"
                f"Monthly EMI: ₹{loan['monthly_emi']:,.2f}\n"
                f"Next due date: {loan['next_due_date']}\n\n"
            )

        return response

    elif any(word in question for word in upi_keywords):
        upi_id = get_demo_upi(user_id)

        if not upi_id:
            return "Your demo UPI ID has not been created yet."

        return f"Your SWYNEX demo UPI ID is: {upi_id}"

    return (
        "I'm Millie, your SWYNEX banking assistant. "
        "I can help with account balances, transactions, "
        "loan details, EMI information and UPI details. "
        "What would you like to know?"
    )
