import json
import re
from datetime import datetime
from pathlib import Path

import pandas as pd
import streamlit as st

# Same file and structure as your original script, so existing data keeps working.
DB_FILE = Path("Custumer_data.json")

st.set_page_config(page_title="Customer Manager", page_icon="🗂️", layout="wide")

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700&display=swap');
    html, body, [class*="css"], .stApp { font-family: 'DM Sans', sans-serif; }
    #MainMenu, footer { visibility: hidden; }
    .block-container { padding-top: 2.2rem; max-width: 1100px; }
    h1, h2, h3 { letter-spacing: -0.02em; }
    [data-testid="stMetric"] {
        background: #ffffff; border: 1px solid #e3e8e7;
        border-radius: 12px; padding: 16px 20px;
    }
    [data-testid="stMetricLabel"] { color: #5b6b69; }
    [data-testid="stSidebar"] { border-right: 1px solid #e3e8e7; }
    </style>
    """,
    unsafe_allow_html=True,
)


# ---------- Data layer ----------
def load() -> dict:
    if DB_FILE.exists():
        content = DB_FILE.read_text().strip()
        if content:
            return json.loads(content)
    return {"Custumer": []}


def save(data: dict) -> None:
    DB_FILE.write_text(json.dumps(data, indent=4))


def clean_phone(raw: str) -> str:
    return re.sub(r"\D", "", raw)


def valid_email(email: str) -> bool:
    return re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email) is not None


def find_by_phone(data: dict, phone: str):
    for c in data["Custumer"]:
        if str(c["phone"]) == phone:
            return c
    return None


def to_frame(customers: list) -> pd.DataFrame:
    if not customers:
        return pd.DataFrame(
            columns=["No.", "Name", "Phone", "Email", "Requirement", "Visits", "First visit"]
        )
    return pd.DataFrame(
        [
            {
                "No.": c.get("Custumer_Count"),
                "Name": c["name"],
                "Phone": str(c["phone"]),
                "Email": c["email"],
                "Requirement": c["req"],
                "Visits": c["visit"],
                "First visit": c["time_of_first_visit"],
            }
            for c in customers
        ]
    )


# ---------- Pages ----------
def page_overview(data: dict):
    st.title("Overview")
    customers = data["Custumer"]

    visits = sum(c["visit"] for c in customers)
    returning = sum(1 for c in customers if c["visit"] > 1)
    today = datetime.now().strftime("%Y-%m-%d")
    new_today = sum(1 for c in customers if c["time_of_first_visit"].startswith(today))

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Customers", len(customers))
    c2.metric("Total visits", visits)
    c3.metric("Returning customers", returning)
    c4.metric("New today", new_today)

    st.subheader("Recent customers")
    if not customers:
        st.info("No customers yet. Use **Register customer** in the sidebar to add the first one.")
        return
    df = to_frame(customers[-5:][::-1])
    st.dataframe(df, use_container_width=True, hide_index=True)


def page_register(data: dict):
    st.title("Register customer")
    st.caption("Add a new customer. Phone number is used as their unique ID.")

    with st.form("register", clear_on_submit=True, border=True):
        col1, col2 = st.columns(2)
        name = col1.text_input("Name")
        phone = col2.text_input("Phone", placeholder="e.g. 9876543210")
        email = st.text_input("Email", placeholder="name@example.com")
        req = st.text_area("Requirement", height=110)
        submitted = st.form_submit_button("Register customer", type="primary")

    if not submitted:
        return

    phone = clean_phone(phone)
    name, email, req = name.strip(), email.strip(), req.strip()

    if not name:
        st.error("Enter the customer's name.")
    elif not 7 <= len(phone) <= 15:
        st.error("Enter a phone number with 7 to 15 digits.")
    elif not valid_email(email):
        st.error("Enter a valid email address, like name@example.com.")
    elif find_by_phone(data, phone):
        st.error("A customer with this phone number already exists. Update their visits instead.")
    else:
        next_no = max((c.get("Custumer_Count", 0) for c in data["Custumer"]), default=0) + 1
        data["Custumer"].append(
            {
                "name": name,
                "phone": phone,
                "email": email,
                "req": req,
                "visit": 1,
                "Custumer_Count": next_no,
                "time_of_first_visit": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            }
        )
        save(data)
        st.success(f"{name} registered as customer #{next_no}.")


def page_find(data: dict):
    st.title("Find & update")
    st.caption("Search by phone number or name.")

    query = st.text_input("Search", placeholder="Type a phone number or name", label_visibility="collapsed")
    if not query.strip():
        st.info("Start typing to find a customer.")
        return

    q = query.strip().lower()
    q_digits = clean_phone(query)
    matches = [
        c
        for c in data["Custumer"]
        if q in c["name"].lower() or (q_digits and q_digits in str(c["phone"]))
    ]

    if not matches:
        st.warning("No customer found. Check the spelling or number, or register them first.")
        return

    labels = {f"{c['name']}  ·  {c['phone']}": c for c in matches}
    choice = st.selectbox("Matches", list(labels), disabled=len(labels) == 1)
    cust = labels[choice]

    with st.container(border=True):
        st.subheader(cust["name"])
        d1, d2, d3 = st.columns(3)
        d1.markdown(f"**Phone**  \n{cust['phone']}")
        d2.markdown(f"**Email**  \n{cust['email']}")
        d3.markdown(f"**Customer no.**  \n#{cust.get('Custumer_Count', '-')}")
        st.markdown(f"**Requirement**  \n{cust['req'] or '-'}")
        st.caption(f"First visit: {cust['time_of_first_visit']}")

    st.subheader("Visits")
    v1, v2 = st.columns([1, 2])
    v1.metric("Current visits", cust["visit"])

    with v2:
        if st.button("Add one visit", type="primary"):
            cust["visit"] += 1
            save(data)
            st.toast("Visit added.")
            st.rerun()

        with st.form("set_visits", border=False):
            new_count = st.number_input("Set visit count", min_value=1, value=cust["visit"], step=1)
            if st.form_submit_button("Save visit count"):
                cust["visit"] = int(new_count)
                save(data)
                st.toast("Visit count saved.")
                st.rerun()

    with st.expander("Delete customer"):
        st.write("This permanently removes the customer and their visit history.")
        if st.button(f"Delete {cust['name']}"):
            data["Custumer"].remove(cust)
            save(data)
            st.toast("Customer deleted.")
            st.rerun()


def page_all(data: dict):
    st.title("All customers")
    df = to_frame(data["Custumer"])

    if df.empty:
        st.info("No customers yet. Use **Register customer** in the sidebar to add the first one.")
        return

    f1, f2 = st.columns([3, 1])
    text = f1.text_input("Filter", placeholder="Filter by name, phone, email or requirement")
    min_visits = f2.number_input("Minimum visits", min_value=1, value=1, step=1)

    if text:
        mask = df.astype(str).apply(lambda col: col.str.contains(text, case=False, na=False)).any(axis=1)
        df = df[mask]
    df = df[df["Visits"] >= min_visits]

    st.caption(f"Showing {len(df)} customer{'s' if len(df) != 1 else ''}")
    st.dataframe(df, use_container_width=True, hide_index=True)
    st.download_button(
        "Download as CSV",
        df.to_csv(index=False).encode("utf-8"),
        file_name="customers.csv",
        mime="text/csv",
    )


# ---------- App ----------
PAGES = {
    "Overview": page_overview,
    "Register customer": page_register,
    "Find & update": page_find,
    "All customers": page_all,
}

with st.sidebar:
    st.markdown("### 🗂️ Customer Manager")
    page = st.radio("Navigate", list(PAGES), label_visibility="collapsed")

PAGES[page](load())