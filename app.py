
import streamlit as st
import mysql.connector
import hashlib
import os
import hmac
import matplotlib.pyplot as plt
import pandas as pd
import csv
import io
# Test MySQL Connection
try:
    connection = mysql.connector.connect(
        **st.secrets["mysql"]
    )

    if connection.is_connected():
        st.success("MySQL Database Connected Successfully!")

    connection.close()

except mysql.connector.Error as error:
    st.error(f"Database connection failed: {error}")
# Page Configuration
st.set_page_config(
    page_title="Personal Expense Tracker",
    page_icon="💰",
    layout="centered"
)

# Session State
if "page" not in st.session_state:
    st.session_state.page = "Register"
if "user_id" not in st.session_state:
    st.session_state.user_id = None

if "username" not in st.session_state:
    st.session_state.username = None
# Main Heading
st.title("💰 Personal Expense Tracker")
st.write("Manage your income and expenses easily!")
st.divider()


# Registration Page
def registration_page():

    st.subheader("📝 Create Your Account")

    with st.form("registration_form"):

        name = st.text_input("Full Name")

        email = st.text_input("Email Address")

        username = st.text_input("Username")

        password = st.text_input(
            "Password",
            type="password"
        )

        confirm_password = st.text_input(
            "Confirm Password",
            type="password"
        )

        submit = st.form_submit_button("Register")

        if submit:

            if not name or not email or not username or not password:
                st.error("Please fill all the fields!")

            elif password != confirm_password:
                st.error("Passwords do not match!")

            else:
                try:
                
        # Generate a secure password hash
                    salt = os.urandom(16)
                    password_hash = hashlib.pbkdf2_hmac(
                    "sha256",
                    password.encode(),
                    salt,
                    600000
                )

                    stored_password = salt.hex() + ":" + password_hash.hex()

        # Connect to MySQL
                    connection = mysql.connector.connect(
                    **st.secrets["mysql"]
                )

                    cursor = connection.cursor()
                    query = """
                    INSERT INTO users
                    (full_name, email, username, password_hash)
                    VALUES (%s, %s, %s, %s)
                    """
                    cursor.execute(
                    query,
                    (name, email, username, stored_password)
            
                    )
                    connection.commit()

                    st.success("Registration successful! Your account is saved.")

                    cursor.close()
                    connection.close()

                except mysql.connector.IntegrityError:
                    st.error("Username or email already exists!")

                except mysql.connector.Error as error:
                    st.error(f"Database error: {error}")

                    st.write("Already have an account?")

    if st.button("Go to Login"):
        st.session_state.page = "Login"
        st.rerun()



# Login Page
def login_page():

    st.subheader("🔐 Login to Your Account")

    with st.form("login_form"):

        username = st.text_input("Username")

        password = st.text_input(
            "Password",
            type="password"
        )

        submit = st.form_submit_button("Login")

        if submit:

            if not username or not password:
                st.error("Please enter username and password!")

            else:
                try:
                    connection = mysql.connector.connect(
                        **st.secrets["mysql"]
                    )

                    cursor = connection.cursor()

                    cursor.execute(
                        "SELECT user_id,password_hash FROM users WHERE username = %s",
                        (username,)
                    )

                    result = cursor.fetchone()

                    cursor.close()
                    connection.close()

                    if result:
                        logged_user_id = result[0]
                        stored_password = result[1]

                        salt_hex, hash_hex = stored_password.split(":")

                        salt = bytes.fromhex(salt_hex)

                        entered_hash = hashlib.pbkdf2_hmac(
                            "sha256",
                            password.encode(),
                            salt,
                            600000
                        )

                        if hmac.compare_digest(
                            entered_hash.hex(),
                            hash_hex
                        ):
                            st.session_state.user_id=logged_user_id
                            st.session_state.username=username
                            st.session_state.page="Dashboard"
                            st.success("Login successful! Welcome!")
                            st.rerun()
                        else:
                            st.error("Incorrect password!")

                    else:
                        st.error("Username not found!")

                except mysql.connector.Error as error:
                    st.error(f"Database error: {error}")
    st.write("Don't have an account?")

    if st.button("Create New Account"):
        st.session_state.page = "Register"
        st.rerun()
def dashboard_page():

    st.title("📊 Personal Expense Tracker")

    st.success(
        f"Welcome, {st.session_state.username}!"
    )

    st.write("Manage your income and expenses here.")

    st.divider()

    menu = st.selectbox(
        "Choose an Option",
        [
            "Add Income",
            "Add Expense",
            "View Transactions",
            "Check Balance",
            "Monthly Summary",
            "Dashboard",
            "Export to CSV"
        ]
    )

    # ADD INCOME
    if menu == "Add Income":

        st.subheader("➕ Add Income")

        with st.form("income_form"):

            category = st.selectbox(
                "Select Category",
                ["Salary", "Business", "Pocket Money", "Other"]
            )

            amount = st.number_input(
                "Enter Amount",
                min_value=0.0,
                step=100.0
            )

            transaction_date = st.date_input("Date")

            description = st.text_input("Description")

            submit = st.form_submit_button("Add Income")

        if submit:

            if amount <= 0:
                st.error("Please enter a valid amount!")

            else:
                try:
                    connection = mysql.connector.connect(
                        **st.secrets["mysql"]
                    )

                    cursor = connection.cursor()

                    cursor.execute(
                        """
                        INSERT INTO transactions
                        (user_id, transaction_type, category,
                        amount, transaction_date, description)
                        VALUES (%s, %s, %s, %s, %s, %s)
                        """,
                        (
                            st.session_state.user_id,
                            "Income",
                            category,
                            amount,
                            transaction_date,
                            description
                        )
                    )

                    connection.commit()
                    cursor.close()
                    connection.close()

                    st.success("Income added successfully!")

                except mysql.connector.Error as error:
                    st.error(f"Database error: {error}")

    # ADD EXPENSE
    elif menu == "Add Expense":

        st.subheader("➖ Add Expense")

        with st.form("expense_form"):

            category = st.selectbox(
                "Select Category",
                [
                    "Food",
                    "Shopping",
                    "Travel",
                    "Education",
                    "Bills",
                    "Entertainment",
                    "Other"
                ]
            )

            amount = st.number_input(
                "Enter Amount",
                min_value=0.0,
                step=100.0
            )

            transaction_date = st.date_input("Date")

            description = st.text_input("Description")

            submit = st.form_submit_button("Add Expense")

        if submit:

            if amount <= 0:
                st.error("Please enter a valid amount!")

            else:
                try:
                    connection = mysql.connector.connect(
                        **st.secrets["mysql"]
                    )

                    cursor = connection.cursor()

                    cursor.execute(
                        """
                        INSERT INTO transactions
                        (user_id, transaction_type, category,
                        amount, transaction_date, description)
                        VALUES (%s, %s, %s, %s, %s, %s)
                        """,
                        (
                            st.session_state.user_id,
                            "Expense",
                            category,
                            amount,
                            transaction_date,
                            description
                        )
                    )

                    connection.commit()
                    cursor.close()
                    connection.close()

                    st.success("Expense added successfully!")

                except mysql.connector.Error as error:
                    st.error(f"Database error: {error}")

    # VIEW TRANSACTIONS
    elif menu == "View Transactions":

        st.subheader("📋 All Transactions")

        try:
            connection = mysql.connector.connect(
                **st.secrets["mysql"]
            )

            cursor = connection.cursor()

            cursor.execute(
                """
                SELECT id, transaction_type, category,
                amount, transaction_date, description
                FROM transactions
                WHERE user_id = %s
                ORDER BY transaction_date DESC, id DESC
                """,
                (st.session_state.user_id,)
            )

            records = cursor.fetchall()

            cursor.close()
            connection.close()

            if records:

                st.dataframe(
                    records,
                    column_config={
                        "id": "ID",
                        "transaction_type": "Type",
                        "category": "Category",
                        "amount": "Amount",
                        "transaction_date": "Date",
                        "description": "Description"
                    },
                    use_container_width=True
                )

            else:
                st.info("No transactions found!")

        except mysql.connector.Error as error:
            st.error(f"Database error: {error}")

    # CHECK BALANCE
    elif menu == "Check Balance":

        st.subheader("💰 Check Balance")

        try:
            connection = mysql.connector.connect(
                **st.secrets["mysql"]
            )

            cursor = connection.cursor()

            cursor.execute(
                """
                SELECT
                COALESCE(SUM(CASE
                    WHEN transaction_type = 'Income'
                    THEN amount ELSE 0 END), 0),

                COALESCE(SUM(CASE
                    WHEN transaction_type = 'Expense'
                    THEN amount ELSE 0 END), 0)

                FROM transactions
                WHERE user_id = %s
                """,
                (st.session_state.user_id,)
            )

            result = cursor.fetchone()

            cursor.close()
            connection.close()

            total_income = float(result[0])
            total_expense = float(result[1])
            balance = total_income - total_expense

            col1, col2, col3 = st.columns(3)

            col1.metric("Total Income", f"₹{total_income:.2f}")

            col2.metric("Total Expense", f"₹{total_expense:.2f}")

            col3.metric("Available Balance", f"₹{balance:.2f}")

        except mysql.connector.Error as error:
            st.error(f"Database error: {error}")

    # MONTHLY SUMMARY
    elif menu == "Monthly Summary":

        st.subheader("📅 Monthly Summary")

        try:
            connection = mysql.connector.connect(
                **st.secrets["mysql"]
            )

            cursor = connection.cursor()

            cursor.execute(
                """
                SELECT
                transaction_type,
                COALESCE(SUM(amount), 0)
                FROM transactions
                WHERE user_id = %s
                AND YEAR(transaction_date) = YEAR(CURDATE())
                AND MONTH(transaction_date) = MONTH(CURDATE())
                GROUP BY transaction_type
                """,
                (st.session_state.user_id,)
            )

            records = cursor.fetchall()

            cursor.close()
            connection.close()

            monthly_income = 0
            monthly_expense = 0

            for record in records:

                if record[0] == "Income":
                    monthly_income = float(record[1])

                elif record[0] == "Expense":
                    monthly_expense = float(record[1])

            monthly_balance = monthly_income - monthly_expense

            st.write("Summary for the Current Month")

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Monthly Income",
                f"₹{monthly_income:.2f}"
            )

            col2.metric(
                "Monthly Expense",
                f"₹{monthly_expense:.2f}"
            )

            col3.metric(
                "Monthly Balance",
                f"₹{monthly_balance:.2f}"
            )

        except mysql.connector.Error as error:
            st.error(f"Database error: {error}")

    # DASHBOARD
    elif menu == "Dashboard":

        st.subheader("📊 Expense Tracker Dashboard")

        try:
            connection = mysql.connector.connect(
                **st.secrets["mysql"]
            )

            cursor = connection.cursor()

            # Income vs Expense
            cursor.execute(
                """
                SELECT transaction_type, SUM(amount)
                FROM transactions
                WHERE user_id = %s
                GROUP BY transaction_type
                """,
                (st.session_state.user_id,)
            )

            records = cursor.fetchall()

            income = 0
            expense = 0

            for record in records:

                if record[0] == "Income":
                    income = float(record[1])

                elif record[0] == "Expense":
                    expense = float(record[1])

            st.write("### Income vs Expense")

            if income + expense > 0:

                fig, ax = plt.subplots()

                ax.pie(
                    [income, expense],
                    labels=["Income", "Expense"],
                    autopct="%1.1f%%",
                    startangle=90
                )

                ax.set_title("Income vs Expense")

                st.pyplot(fig)

                plt.close(fig)
                # Expense Category Analysis

                connection = mysql.connector.connect(
                    **st.secrets["mysql"]
                )

                cursor = connection.cursor()

                cursor.execute(
                    """
                    SELECT category, SUM(amount)
                    FROM transactions
                    WHERE user_id = %s
                    AND transaction_type = 'Expense'
                    GROUP BY category
                    """,
                    (st.session_state.user_id,)
                )

                expense_records = cursor.fetchall()

                cursor.close()
                connection.close()

                if expense_records:

                    categories = [
                        record[0] for record in expense_records
                    ]

                    amounts = [
                        float(record[1]) for record in expense_records
                    ]

                    fig2, ax2 = plt.subplots()

                    ax2.pie(
                        amounts,
                        labels=categories,
                        autopct="%1.1f%%",
                        startangle=90
                    )

                    ax2.set_title("Expense Category Analysis")

                    st.pyplot(fig2)

                    plt.close(fig2)

                else:
                    st.info("No expense records available.")
            else:
                st.info("No transactions available.")

            cursor.close()
            connection.close()

        except mysql.connector.Error as error:
            st.error(f"Database error: {error}")
        # EXPORT TO CSV
    elif menu == "Export to CSV":

        st.subheader("📥 Export Transactions to CSV")

        try:
            connection = mysql.connector.connect(
                **st.secrets["mysql"]
            )

            cursor = connection.cursor()

            cursor.execute(
                """
                SELECT id, transaction_type, category,
                amount, transaction_date, description
                FROM transactions
                WHERE user_id = %s
                ORDER BY transaction_date ASC, id ASC
                """,
                (st.session_state.user_id,)
            )

            records = cursor.fetchall()

            columns = [
                "ID",
                "Transaction Type",
                "Category",
                "Amount",
                "Date",
                "Description"
            ]

            cursor.close()
            connection.close()

            if records:

                df = pd.DataFrame(
                    records,
                    columns=columns
                )

                csv = df.to_csv(index=False).encode("utf-8")

                st.download_button(
                    label="Download Transactions CSV",
                    data=csv,
                    file_name="Personal_Expense_Tracker_Report.csv",
                    mime="text/csv",
                    key="download_transactions"
                )

                st.success("Your CSV file is ready!")

            else:
                st.info("No transactions available to export.")

        except mysql.connector.Error as error:
            st.error(f"Database error: {error}")
    # LOGOUT
    st.divider()
    if st.button("Logout",key="dashboard_logout"):
        st.session_state.user_id = None
        st.session_state.username = None
        st.session_state.page = "Login"
        st.rerun()


# Page Navigation
if st.session_state.page == "Register":
    registration_page()

elif st.session_state.page == "Login":
    login_page()

elif st.session_state.page == "Dashboard":
    dashboard_page()