import streamlit as st
import pandas as pd
import hashlib
import os
import time
import random

# --- CONFIG ---
st.set_page_config(page_title="SmartBrick 🧱", page_icon="🏠", layout="centered")

# --- Helper Functions ---
def hash_password(password):
    return hashlib.sha256(str.encode(password)).hexdigest()

def verify_password(password, hashed_password):
    return hash_password(password) == hashed_password

def load_users():
    if os.path.exists("users.csv"):
        return pd.read_csv("users.csv")
    else:
        return pd.DataFrame(columns=["username", "password"])

def save_user(username, password):
    users = load_users()
    if username in users["username"].values:
        return False
    new_user = pd.DataFrame([[username, hash_password(password)]], columns=["username", "password"])
    users = pd.concat([users, new_user], ignore_index=True)
    users.to_csv("users.csv", index=False)
    return True

# --- Session State ---
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "page" not in st.session_state:
    st.session_state.page = "signup"

# --- Switch Page Function ---
def switch_page(page_name):
    st.session_state.page = page_name
    st.experimental_rerun()

# --- SIGN UP PAGE ---
def signup_page():
    st.markdown("<h1 style='text-align:center; color:#FF5733;'>🏠 SmartBrick</h1>", unsafe_allow_html=True)
    st.markdown("### 🧱 Create your SmartBrick Account")

    username = st.text_input("Choose a Username")
    password = st.text_input("Create a Password", type="password")

    if st.button("Sign Up"):
        if len(username) < 3 or len(password) < 3:
            st.warning("⚠️ Username and password must be at least 3 characters long.")
        else:
            if save_user(username, password):
                st.success("✅ Account created successfully! Redirecting to login...")
                time.sleep(1.5)
                switch_page("login")
            else:
                st.error("⚠️ Account already exists. Please login instead.")

    st.markdown("<p style='text-align:right;'>Already have an account?</p>", unsafe_allow_html=True)
    if st.button("Go to Login"):
        switch_page("login")

# --- LOGIN PAGE ---
def login_page():
    st.markdown("<h1 style='text-align:center; color:#FF5733;'>🏠 SmartBrick</h1>", unsafe_allow_html=True)
    st.markdown("### 🔐 Login to SmartBrick")

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        users = load_users()
        if username in users["username"].values:
            stored_hash = users.loc[users["username"] == username, "password"].values[0]
            if verify_password(password, stored_hash):
                st.success(f"Welcome back, {username}! Redirecting...")
                st.session_state.logged_in = True
                time.sleep(1)
                st.rerun()
            else:
                st.error("❌ Incorrect password.")
        else:
            st.error("❌ Username not found. Please sign up first.")

    st.markdown("<p style='text-align:right;'>Don’t have an account?</p>", unsafe_allow_html=True)
    if st.button("Go to Sign Up"):
        switch_page("signup")

# --- MAIN APP ---
def main_app():
    st.title("🏠 SmartBrick - Home Price Prediction")
    st.markdown("### Fill in the details below to estimate your house price")

    # Load data.csv
    df = pd.read_csv("data.csv")

    # 1️⃣ State Selection
    states = sorted(df["State"].dropna().unique())
    state = st.selectbox("Select State", states)

    # 2️⃣ City Dropdown (based on selected state)
    cities = sorted(df[df["State"] == state]["City"].dropna().unique())
    city = st.selectbox("Select City", cities)

    # 3️⃣ Locality Dropdown (based on selected city)
    localities = sorted(df[df["City"] == city]["Locality"].dropna().unique())
    locality = st.selectbox("Select Locality", localities)

    # 4️⃣ Property Type
    property_type = st.radio("Select Property Type", ["Flat", "Independent House"])

    # 5️⃣ Furnishing
    furnishing = st.radio("Furnishing Type", ["Furnished", "Non-Furnished"])

    # 6️⃣ Conditional Fields
    if furnishing == "Furnished":
        bhk = st.selectbox("Select BHK", ["1 BHK", "2 BHK", "3 BHK", "4+ BHK"])
        parking = st.radio("Parking Available?", ["Yes", "No"])
    else:
        size = st.number_input("Enter House Size (in sq.ft)", min_value=200, max_value=10000, step=50)

    # 7️⃣ Predict Button
    if st.button("🔍 Predict House Price"):
        st.info("Generating price estimate...")

        # Dummy prediction (replace later with ML model)
        predicted_price = round(random.uniform(20, 200), 2)

        st.success(f"💰 Estimated Price: ₹ {predicted_price} Lakhs")
        st.balloons()

        st.markdown("### 📋 Summary of Your Input:")
        st.write({
            "State": state,
            "City": city,
            "Locality": locality,
            "Property Type": property_type,
            "Furnishing": furnishing,
            "BHK / Size": bhk if furnishing == "Furnished" else size,
            "Parking": parking if furnishing == "Furnished" else "N/A"
        })

# --- ROUTING ---
if not st.session_state.logged_in:
    if st.session_state.page == "signup":
        signup_page()
    elif st.session_state.page == "login":
        login_page()
else:
    main_app()
