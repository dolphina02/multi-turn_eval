"""Finance payment processing scenario."""
from .base import Scenario, Turn, ExpectedCall

finance_scenario = Scenario(
    name="finance_payment_workflow",
    description="Multi-turn finance payment processing workflow",
    domain="finance",
    turns=[
        Turn(
            turn_number=1,
            user_message="Create an invoice for customer ABC Corp with $5,000 in consulting services, due in 30 days.",
            expected_call=ExpectedCall(
                decision="call",
                tool_name="create_invoice",
                arguments={
                    "customer_id": "abc_corp",
                    "line_items": ["consulting_services"],
                    "due_date": "30_days"
                }
            )
        ),
        Turn(
            turn_number=2,
            user_message="Validate the customer's credit card payment method before processing.",
            expected_call=ExpectedCall(
                decision="call",
                tool_name="validate_payment_method",
                arguments={
                    "customer_id": "abc_corp",
                    "payment_method_id": "credit_card"
                }
            )
        ),
        Turn(
            turn_number=3,
            user_message="Process the payment of $5,000 using the validated credit card.",
            expected_call=ExpectedCall(
                decision="call",
                tool_name="process_payment",
                arguments={
                    "invoice_id": "abc_corp_invoice",
                    "payment_method_id": "credit_card",
                    "amount": 5000
                }
            )
        ),
        Turn(
            turn_number=4,
            user_message="Send a payment receipt to the customer's email.",
            expected_call=ExpectedCall(
                decision="call",
                tool_name="send_payment_receipt",
                arguments={
                    "transaction_id": "payment_transaction",
                    "customer_email": "billing@abccorp.com"
                }
            )
        ),
        Turn(
            turn_number=5,
            user_message="Update the accounting system with this transaction under revenue account 4000.",
            expected_call=ExpectedCall(
                decision="call",
                tool_name="update_accounting_system",
                arguments={
                    "transaction_id": "payment_transaction",
                    "account_code": "4000"
                }
            )
        ),
        Turn(
            turn_number=6,
            user_message="Generate an accounts receivable aging report for this month.",
            expected_call=ExpectedCall(
                decision="call",
                tool_name="generate_financial_report",
                arguments={
                    "report_type": "ar_aging",
                    "period": "current_month"
                }
            )
        ),
        Turn(
            turn_number=7,
            user_message="Perfect, payment processed successfully!",
            expected_call=ExpectedCall(
                decision="no_call"
            )
        ),
    ]
)
