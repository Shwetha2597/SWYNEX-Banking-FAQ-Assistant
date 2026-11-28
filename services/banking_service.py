
from services.account_service import create_demo_account
from services.transaction_service import create_demo_transactions
from services.loan_service import create_demo_loans
from services.upi_service import create_demo_upi


def initialize_customer_banking(user):
    """
    Prepare demo banking services for a registered SWYNEX customer.
    """

    user_id = user["id"]
    full_name = user["full_name"]

    # Create or retrieve the customer's demo bank account
    account = create_demo_account(user_id)

    # Add sample transactions and loans only if none exist
    create_demo_transactions(user_id)
    create_demo_loans(user_id)

    # Create or retrieve the customer's demo UPI ID
    upi_id = create_demo_upi(user_id, full_name)

    return {
        "account": account,
        "upi_id": upi_id,
        "banking_ready": True
    }
