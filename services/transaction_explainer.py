
def explain_transaction(transaction):
    """
    Explain a simulated banking transaction using its stored details.
    """

    description = transaction.get("description", "Unknown transaction")
    transaction_type = transaction.get("transaction_type", "Unknown")
    amount = float(transaction.get("amount", 0))
    status = str(transaction.get("status", "Unknown")).strip().lower()

    explanations = {
        "successful": {
            "meaning": "Your transaction was processed successfully.",
            "possible_reason": "The transaction was completed and recorded in the demo banking system.",
            "action": "Check your account balance and transaction history."
        },
        "pending": {
            "meaning": "Your transaction is still being processed.",
            "possible_reason": "Processing delays, network issues or confirmation delays may cause a pending status.",
            "action": "Wait for the status to update. Avoid making the same payment again until you verify its status."
        },
        "failed": {
            "meaning": "Your transaction was not completed successfully.",
            "possible_reason": "Possible reasons include insufficient balance, network problems or a declined payment.",
            "action": "Check your transaction history before trying again."
        },
        "declined": {
            "meaning": "The transaction was declined.",
            "possible_reason": "The payment may have been rejected by the payment system or banking service.",
            "action": "Check the reason for rejection before retrying."
        }
    }

    result = explanations.get(status, {
        "meaning": f"The transaction has an unrecognized status: {status}.",
        "possible_reason": "The system does not have enough information to explain this status.",
        "action": "Contact customer support for clarification."
    })

    return {
        "description": description,
        "transaction_type": transaction_type,
        "amount": amount,
        "status": status.title(),
        **result,
        "disclaimer": "This explanation uses simulated SWYNEX transaction data. It does not verify real bank transactions."
    }
