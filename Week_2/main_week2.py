import streamlit as st
from fee_week2 import FeeManagement
st.title("ERP Management System")
st.subheader("Week 2 - Fee Management")
if "fees_week2" not in st.session_state:
    st.session_state.fees_week2 = []
manager = FeeManagement()
manager.fees = st.session_state.fees_week2
st.header("Add Fee Record")
fee_id = st.text_input("Fee ID")
student_id = st.text_input("Student ID")
total_fee = st.number_input("Total Fee", min_value=0)
if st.button("Add Fee"):
    if fee_id and student_id and total_fee > 0:
        if any(f.fee_id == fee_id for f in manager.fees):
            st.error("Fee ID already exists")
        else:
            manager.add_fee(fee_id, student_id, total_fee)
            st.session_state.fees_week2 = manager.fees
            st.success("Fee added successfully!")
    else:
        st.warning("Please enter all details")
st.divider()
st.header("Search Fee by Student ID")
search_id = st.text_input("Enter Student ID", key="search")
if st.button("Search Fee"):
    result = manager.search_fee(search_id)
    if result:
        st.dataframe(result, use_container_width=True)
    else:
        st.warning("No fee record found")
st.divider()
st.header("Update Payment Status")
update_id = st.text_input("Enter Fee ID", key="update")
status = st.selectbox("Payment Status", ["Pending", "Paid"])
if st.button("Update Status"):
    if manager.update_status(update_id, status):
        st.session_state.fees_week2 = manager.fees
        st.success("Payment status updated!")
    else:
        st.error("Fee ID not found")
st.divider()
st.header("Pending Fees")
pending = manager.pending_fees()
if pending:
    st.dataframe(pending, use_container_width=True)
else:
    st.info("No pending fees")
st.divider()
st.header("Generate Fee Receipt")
receipt_id = st.text_input("Enter Fee ID for Receipt", key="receipt")
if st.button("Generate Receipt"):
    found_fee = None
    for fee in manager.fees:
        if fee.fee_id == receipt_id:
            found_fee = fee
            break
    if found_fee:
        receipt = f"""
        ERP MANAGEMENT SYSTEM
        FEE PAYMENT RECEIPT
        Fee ID: {found_fee.fee_id}
        Student ID: {found_fee.student_id}
        Total Fee: Rs. {found_fee.total_fee}
        Payment Status: {found_fee.payment_status}
        Thank you!
        """
        st.text(receipt)
        st.download_button(
            label="Download Receipt",
            data=receipt,
            file_name=f"Receipt_{receipt_id}.txt",
            mime="text/plain"
        )
    else:
        st.error("Fee record not found")
