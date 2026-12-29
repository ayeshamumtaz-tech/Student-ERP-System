
from datetime import datetime
from uuid import uuid4
from storage import load_fees, save_fees


class FeeManagement:

    def __init__(self):
        self.fees = load_fees()

    def create_fee(self, student_id, student_name, fee_type, amount):

        if not student_id or not student_name or not fee_type:
            return False, "All fields are required!"

        try:
            amount = float(amount)
        except (ValueError, TypeError):
            return False, "Enter a valid amount!"

        if amount <= 0:
            return False, "Amount must be greater than zero!"

        fee = {
            "fee_id": str(uuid4())[:8].upper(),
            "student_id": student_id,
            "student_name": student_name,
            "fee_type": fee_type,
            "total_amount": amount,
            "paid_amount": 0,
            "status": "Pending",
            "payments": []
        }

        self.fees.append(fee)
        save_fees(self.fees)

        return True, "Fee record created successfully!"

    def make_payment(self, fee_id, amount):

        try:
            amount = float(amount)
        except (ValueError, TypeError):
            return False, "Enter a valid payment amount!"

        if amount <= 0:
            return False, "Payment must be greater than zero!"

        for fee in self.fees:

            if fee["fee_id"] == fee_id:

                remaining = fee["total_amount"] - fee["paid_amount"]

                if amount > remaining:
                    return False, "Payment exceeds remaining fee!"

                receipt_id = "REC-" + str(uuid4())[:8].upper()

                payment = {
                    "receipt_id": receipt_id,
                    "amount": amount,
                    "date": datetime.now().strftime("%Y-%m-%d %H:%M")
                }

                fee["payments"].append(payment)
                fee["paid_amount"] += amount

                if fee["paid_amount"] == fee["total_amount"]:
                    fee["status"] = "Paid"
                else:
                    fee["status"] = "Partial"

                save_fees(self.fees)

                return True, receipt_id

        return False, "Fee record not found!"

    def search_student(self, student_id):

        return [
            fee for fee in self.fees
            if fee["student_id"].lower() == student_id.lower()
        ]

    def pending_fees(self):

        return [
            fee for fee in self.fees
            if fee["status"] != "Paid"
        ]

    def generate_receipt(self, receipt_id):

        for fee in self.fees:

            for payment in fee["payments"]:

                if payment["receipt_id"] == receipt_id:

                    receipt = f"""
--------------------------------
       STUDENT FEE RECEIPT
--------------------------------
Receipt ID: {receipt_id}
Student ID: {fee['student_id']}
Student Name: {fee['student_name']}
Fee Type: {fee['fee_type']}
Payment Amount: Rs. {payment['amount']}
Payment Date: {payment['date']}
Total Fee: Rs. {fee['total_amount']}
Paid Amount: Rs. {fee['paid_amount']}
Remaining Fee: Rs. {fee['total_amount'] - fee['paid_amount']}
Status: {fee['status']}
--------------------------------
          THANK YOU
--------------------------------
"""
                    return receipt

        return "Invalid receipt ID!"
