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
    def search_fee(self, student_id):
        result = []
        for fee in self.fees:
            if fee.student_id == student_id:
                result.append(fee.display_fee())
        return result
    def update_status(self, fee_id, status):
        for fee in self.fees:
            if fee.fee_id == fee_id:
                fee.payment_status = status
                return True
        return False
    def pending_fees(self):
        return [
            fee.display_fee()
            for fee in self.fees
            if fee.payment_status == "Pending"
        ]
