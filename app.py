import streamlit as st
import sqlite3
import pandas as pd
# -----------------------------
# Page Configuration
# -----------------------------
st.set_page_config(
    page_title="Blood Donor Finder",
    page_icon="🩸",
    layout="wide"
)
# -----------------------------
# Custom CSS
# -----------------------------
st.markdown("""
<style>
.main {
    background-color: #f8f9fa;
}
.stButton > button {
    background-color: #d90429;
    color: white;
    border-radius: 10px;
    height: 50px;
    width: 100%;
    font-size: 18px;
}
.stButton > button:hover {
    background-color: #ef233c;
}
</style>
""", unsafe_allow_html=True)
# -----------------------------
# Database Connection
# -----------------------------
conn = sqlite3.connect("blood.db", check_same_thread=False)
cursor = conn.cursor()
# -----------------------------
# Sidebar
# -----------------------------
st.sidebar.title("🩸 Blood Donor Finder")
st.markdown("""
# 🩸 Blood Donor Finder
### ❤️ Donate Blood, Save Lives ❤️
Connecting blood donors with people in need.
---
""")
menu = st.sidebar.radio(
    "Navigation",
    [
    "🏠 Home",
    "📊 Dashboard",
    "📝 Register Donor",
    "📋 View Donors",
    "🔍 Search Donor",
    "✏️ Update Donor",
    "❌ Delete Donor",
    "🚨 Emergency Request",
    "📋 View Emergency Requests"
]
)
# -----------------------------
# HOME
# -----------------------------
if menu == "🏠 Home":

    st.title("🩸 Blood Donor Finder")

    st.header("❤️ Donate Blood, Save Lives")

    st.write("""
Welcome to the Blood Donor Finder Application.
This app helps connect blood donors with people who need blood during emergencies.
""")

    col1, col2, col3 = st.columns(3)

    cursor.execute("SELECT COUNT(*) FROM donors")
    total = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(DISTINCT city) FROM donors")
    cities = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(DISTINCT blood_group) FROM donors")
    groups = cursor.fetchone()[0]

    col1.metric("👥 Total Donors", total)
    col2.metric("🏙️ Cities", cities)
    col3.metric("🩸 Blood Groups", groups)

# -----------------------------
# DASHBOARD
# -----------------------------
elif menu == "📊 Dashboard":

    st.title("📊 Dashboard")

    cursor.execute("SELECT COUNT(*) FROM donors")
    total_donors = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(DISTINCT city) FROM donors")
    total_cities = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(DISTINCT blood_group) FROM donors")
    total_groups = cursor.fetchone()[0]

    col1, col2, col3 = st.columns(3)
    col1.metric(
    label="👥 Total Donors",
    value=total
)
    col2.metric("🏙️ Cities", total_cities)
    col3.metric("🩸 Blood Groups", total_groups)
    st.divider()

    st.subheader("🩸 Blood Group Distribution")

    cursor.execute("""
        SELECT blood_group, COUNT(*)
        FROM donors
        GROUP BY blood_group
    """)

    blood_data = cursor.fetchall()

    if blood_data:

        blood_df = pd.DataFrame(
            blood_data,
            columns=["Blood Group", "Count"]
        )

        st.bar_chart(
            blood_df.set_index("Blood Group")
        )

    st.divider()

    st.subheader("🏙️ City-wise Donors")

    cursor.execute("""
        SELECT city, COUNT(*)
        FROM donors
        GROUP BY city
    """)

    city_data = cursor.fetchall()

    if city_data:

        city_df = pd.DataFrame(
            city_data,
            columns=["City", "Donors"]
        )

        st.bar_chart(
            city_df.set_index("City")
        )

# -----------------------------
# REGISTER DONOR
# -----------------------------
elif menu == "📝 Register Donor":

    st.title("📝 Register Donor")

    name = st.text_input("Full Name")
    age = st.number_input("Age", 18, 65)

    gender = st.selectbox(
        "Gender",
        ["Male", "Female", "Other"]
    )

    blood = st.selectbox(
        "Blood Group",
        ["A+","A-","B+","B-","AB+","AB-","O+","O-"]
    )

    city = st.text_input("City")
    phone = st.text_input("Phone Number")

    if st.button("Register"):

        cursor.execute(
            """
            INSERT INTO donors
            (name, age, gender, blood_group, city, phone)
            VALUES (?,?,?,?,?,?)
            """,
            (name, age, gender, blood, city, phone)
        )

        conn.commit()

        st.success("✅ Donor Registered Successfully!")

# -----------------------------
# VIEW DONORS
# -----------------------------
elif menu == "📋 View Donors":

    st.title("📋 Registered Donors")

    cursor.execute("SELECT * FROM donors")
    rows = cursor.fetchall()

    if rows:

        df = pd.DataFrame(
            rows,
            columns=[
                "ID",
                "Name",
                "Age",
                "Gender",
                "Blood Group",
                "City",
                "Phone"
            ]
        )

        st.dataframe(df, use_container_width=True)

    else:

        st.info("No donors registered yet.")

# -----------------------------
# SEARCH DONOR
# -----------------------------
elif menu == "🔍 Search Donor":

    st.title("🔍 Search Blood Donors")

    blood = st.selectbox(
        "Select Blood Group",
        ["A+","A-","B+","B-","AB+","AB-","O+","O-"]
    )

    city = st.text_input("Enter City")

    if st.button("Search"):

        cursor.execute(
            """
            SELECT * FROM donors
            WHERE blood_group=? AND LOWER(city)=LOWER(?)
            """,
            (blood, city)
        )

        result = cursor.fetchall()

        if result:

            st.success(f"Found {len(result)} donor(s)")

            df = pd.DataFrame(
                result,
                columns=[
                    "ID",
                    "Name",
                    "Age",
                    "Gender",
                    "Blood Group",
                    "City",
                    "Phone"
                ]
            )

            st.dataframe(df, use_container_width=True)

        else:

            st.error("❌ No matching donor found.")
            # -----------------------------
# UPDATE DONOR
# -----------------------------
elif menu == "✏️ Update Donor":

    st.title("✏️ Update Donor")

    donor_id = st.number_input("Enter Donor ID", min_value=1, step=1)

    if st.button("Load Donor"):

        cursor.execute("SELECT * FROM donors WHERE id=?", (donor_id,))
        donor = cursor.fetchone()

        if donor:

            st.session_state["donor"] = donor

        else:

            st.error("Donor not found!")

    if "donor" in st.session_state:

        donor = st.session_state["donor"]

        name = st.text_input("Name", donor[1])
        age = st.number_input("Age", 18, 65, donor[2])

        gender = st.selectbox(
            "Gender",
            ["Male", "Female", "Other"],
            index=["Male","Female","Other"].index(donor[3])
        )

        blood = st.selectbox(
            "Blood Group",
            ["A+","A-","B+","B-","AB+","AB-","O+","O-"],
            index=["A+","A-","B+","B-","AB+","AB-","O+","O-"].index(donor[4])
        )

        city = st.text_input("City", donor[5])
        phone = st.text_input("Phone", donor[6])

        if st.button("Update Donor"):

            cursor.execute(
                """
                UPDATE donors
                SET
                name=?,
                age=?,
                gender=?,
                blood_group=?,
                city=?,
                phone=?
                WHERE id=?
                """,
                (
                    name,
                    age,
                    gender,
                    blood,
                    city,
                    phone,
                    donor_id
                )
            )

            conn.commit()

            del st.session_state["donor"]

            st.success("✅ Donor Updated Successfully!")
            # -----------------------------
# DELETE DONOR
# -----------------------------
elif menu == "❌ Delete Donor":

    st.title("❌ Delete Donor")

    donor_id = st.number_input(
        "Enter Donor ID",
        min_value=1,
        step=1,
        key="delete_id"
    )

    cursor.execute(
        "SELECT * FROM donors WHERE id=?",
        (donor_id,)
    )

    donor = cursor.fetchone()

    if donor:

        st.write("### Donor Details")

        st.write(f"**Name:** {donor[1]}")
        st.write(f"**Blood Group:** {donor[4]}")
        st.write(f"**City:** {donor[5]}")
        st.write(f"**Phone:** {donor[6]}")

        confirm = st.checkbox(
            "I confirm that I want to delete this donor."
        )

        if confirm:

            if st.button("Delete Donor"):

                cursor.execute(
                    "DELETE FROM donors WHERE id=?",
                    (donor_id,)
                )

                conn.commit()

                st.success("✅ Donor deleted successfully!")

    else:

        st.warning("No donor found with this ID.")
        # -----------------------------
# EMERGENCY REQUEST
# -----------------------------
elif menu == "🚨 Emergency Request":

    st.title("🚨 Emergency Blood Request")

    patient = st.text_input("👤 Patient Name")

    blood = st.selectbox(
        "🩸 Required Blood Group",
        ["A+","A-","B+","B-","AB+","AB-","O+","O-"]
    )

    hospital = st.text_input("🏥 Hospital Name")

    city = st.text_input("🏙️ City")

    contact = st.text_input("📞 Contact Number")

    if st.button("Submit Request"):

        cursor.execute(
            """
            INSERT INTO emergency_requests
            (patient_name,blood_group,hospital,city,contact)
            VALUES (?,?,?,?,?)
            """,
            (
                patient,
                blood,
                hospital,
                city,
                contact
            )
        )

        conn.commit()

        st.success("✅ Emergency Request Submitted!")

        st.balloons()
        # -----------------------------
# VIEW EMERGENCY REQUESTS
# -----------------------------
elif menu == "📋 View Emergency Requests":

    st.title("📋 Emergency Requests")

    cursor.execute("SELECT * FROM emergency_requests")

    rows = cursor.fetchall()

    if rows:

        df = pd.DataFrame(
            rows,
            columns=[
                "ID",
                "Patient",
                "Blood Group",
                "Hospital",
                "City",
                "Contact"
            ]
        )

        st.dataframe(
            df,
            use_container_width=True
        )

    else:

        st.info("No emergency requests available.")