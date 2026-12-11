
class Fee:
    def __init__(self, fee_id, student_id, total_fee, payment_status):
        self.fee_id = fee_id
        self.student_id = student_id
        self.total_fee = total_fee
        self.payment_status = payment_status

    def display_fee(self):
        return {
            "Fee ID": self.fee_id,
            "Student ID": self.student_id,
            "Total Fee": self.total_fee,
            "Payment Status": self.payment_status
        }


class FeeManagement:
    def __init__(self):
        self.fees = []

    def add_fee(self, fee_id, student_id, total_fee):
        fee = Fee(fee_id, student_id, total_fee, "Pending")
        self.fees.append(fee)

    def view_fees(self):
        return [fee.display_fee() for fee in self.fees]
