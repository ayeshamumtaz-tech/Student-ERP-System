
import streamlit as st
from auth import register_user, login_user
from fee import FeeManagement

st.set_page_config(
    page_title="Student ERP System",
    page_icon="🎓",
    layout="wide"
)

if "page" not in st.session_state:
    st.session_state.page = "login"

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "receipt_id" not in st.session_state:
    st.session_state.receipt_id = None

st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #101828, #243B55);
}
h1, h2, h3, p, label {
    color: white !important;
}
div.stButton > button {
    width: 100%;
    border-radius: 10px;
    height: 42px;
    background-color: #2878B5;
    color: white;
}
</style>
""", unsafe_allow_html=True)


# LOGIN PAGE
if not st.session_state.logged_in:

    st.title("🎓 Student ERP System")
    st.caption("Student Fee Management Portal")

    if st.session_state.page == "login":

        st.header("🔐 Log In")

        email = st.text_input("Email Address")
        password = st.text_input("Password", type="password")

        if st.button("Log In"):
            success, result = login_user(email, password)

            if success:
                st.session_state.logged_in = True
                st.session_state.username = result
                st.rerun()
            else:
                st.error(result)

        st.write("Don't have an account?")

        if st.button("Register Now"):
            st.session_state.page = "signup"
            st.rerun()

    else:

        st.header("📝 Create New Account")

        name = st.text_input("Full Name")
        email = st.text_input("Email Address")
        password = st.text_input("Create Password", type="password")
        confirm = st.text_input("Confirm Password", type="password")

        if st.button("Sign Up"):
            success, message = register_user(
                name, email, password, confirm
            )

            if success:
                st.success(message)
                st.session_state.page = "login"
            else:
                st.error(message)

        if st.button("Back to Login"):
            st.session_state.page = "login"
            st.rerun()


# FEE MANAGEMENT DASHBOARD
else:

    fee_manager = FeeManagement()

    st.title("🎓 Student ERP Dashboard")
    st.success(f"Welcome, {st.session_state.username}!")

    if st.button("Logout"):
        st.session_state.logged_in = False
        st.session_state.page = "login"
        st.rerun()

    st.divider()

    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "Add Fee",
        "Make Payment",
        "Search Fee",
        "Pending Fees",
        "Receipt"
    ])

    # ADD FEE
    with tab1:

        st.subheader("Create Student Fee Record")

        student_id = st.text_input("Student ID")
        student_name = st.text_input("Student Name")
        fee_type = st.selectbox(
            "Fee Type",
            ["Semester Fee", "Admission Fee", "Exam Fee", "Other"]
        )
        amount = st.number_input(
            "Total Fee Amount",
            min_value=0.0,
            step=500.0
        )

        if st.button("Create Fee Record"):

            success, message = fee_manager.create_fee(
                student_id, student_name, fee_type, amount
            )

            if success:
                st.success(message)
            else:
                st.error(message)

    # MAKE PAYMENT
    with tab2:

        st.subheader("Student Fee Payment")

        if fee_manager.fees:

            fee_options = {
                fee["fee_id"]: fee
                for fee in fee_manager.fees
                if fee["status"] != "Paid"
            }

            if fee_options:

                selected_id = st.selectbox(
                    "Select Fee Record",
                    list(fee_options.keys()),
                    format_func=lambda x: (
                        fee_options[x]["student_name"]
                        + " - "
                        + fee_options[x]["student_id"]
                    )
                )

                selected_fee = fee_options[selected_id]

                remaining = (
                    selected_fee["total_amount"]
                    - selected_fee["paid_amount"]
                )

                st.info(f"Remaining Fee: Rs. {remaining:,.2f}")

                payment_amount = st.number_input(
                    "Payment Amount",
                    min_value=0.0,
                    max_value=float(remaining),
                    step=500.0
                )

                if st.button("Submit Payment"):

                    success, result = fee_manager.make_payment(
                        selected_id, payment_amount
                    )

                    if success:
                        st.session_state.receipt_id = result
                        st.success("Payment successful!")
                        st.info(f"Receipt ID: {result}")
                    else:
                        st.error(result)

            else:
                st.info("No pending payments available.")

        else:
            st.info("No fee records found. Create a fee record first.")

    # SEARCH FEE
    with tab3:

        st.subheader("Search Fee by Student ID")

        search_id = st.text_input("Enter Student ID")

        if st.button("Search Student"):

            results = fee_manager.search_student(search_id)

            if results:

                for fee in results:

                    st.write(f"Student: {fee['student_name']}")
                    st.write(f"Fee ID: {fee['fee_id']}")
                    st.write(f"Total Fee: Rs. {fee['total_amount']}")
                    st.write(f"Paid: Rs. {fee['paid_amount']}")
                    st.write(
                        f"Remaining: Rs. "
                        f"{fee['total_amount'] - fee['paid_amount']}"
                    )
                    st.write(f"Status: {fee['status']}")
                    st.divider()

            else:
                st.warning("Student fee record not found.")

    # PENDING FEES
    with tab4:

        st.subheader("Pending Fee Records")

        pending = fee_manager.pending_fees()

        if pending:

            for fee in pending:

                st.write(f"Student: {fee['student_name']}")
                st.write(f"Student ID: {fee['student_id']}")
                st.write(f"Remaining: Rs. "
                         f"{fee['total_amount'] - fee['paid_amount']}")
                st.write(f"Status: {fee['status']}")
                st.divider()

        else:
            st.success("No pending fees!")

    # RECEIPT
    with tab5:

        st.subheader("Generate Payment Receipt")

        receipt_id = st.text_input(
            "Enter Receipt ID",
            value=st.session_state.receipt_id or ""
        )

        if st.button("Generate Receipt"):

            receipt = fee_manager.generate_receipt(receipt_id)

            if receipt.startswith("Invalid"):
                st.error(receipt)
            else:
                st.session_state.generated_receipt = receipt

        if st.session_state.get("generated_receipt"):

            st.code(st.session_state.generated_receipt)

            st.download_button(
                "Download Receipt",
                data=st.session_state.generated_receipt,
                file_name="fee_receipt.txt",
                mime="text/plain"
            )
