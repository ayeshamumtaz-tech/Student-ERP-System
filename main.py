
import streamlit as st
from fee import FeeManagement

st.title("ERP Management System")
st.subheader("Fee Management Module")

if "fees" not in st.session_state:
    st.session_state.fees = []

manager = FeeManagement()
manager.fees = st.session_state.fees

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
            st.session_state.fees = manager.fees
            st.success("Fee added successfully!")
    else:
        st.warning("Please enter all details")

st.header("View Fee Records")

records = manager.view_fees()

if records:
    st.dataframe(records, use_container_width=True)
else:
    st.info("No fee records available")

