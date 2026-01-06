import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import time
# --- CONFIGURATION ---
API_URL = "http://127.0.0.1:8000"

st.set_page_config(page_title="FastFinance Cockpit", page_icon="💰", layout="wide")

# --- HELPER FUNCTIONS ---

def login(username, password):
    """Authenticates user and retrieves JWT Token."""
    try:
        response = requests.post(
            f"{API_URL}/auth/login",
            data={"username": username, "password": password}
        )
        if response.status_code == 200:
            return response.json()
        else:
            return None
    except Exception as e:
        st.error(f"Connection Error: {e}")
        return None

def get_dashboard_data(token):
    """Fetches dashboard metrics and logs."""
    headers = {"Authorization": f"Bearer {token}"}
    try:
        response = requests.get(f"{API_URL}/dashboard/", headers=headers)
        if response.status_code == 200:
            return response.json()
        elif response.status_code == 401:
            return "UNAUTHORIZED"
        return None
    except:
        return None
    
def get_expenses(token):
    """Fetches the list of expenses."""
    
    headers = {"Authorization": f"Bearer {token}"} 
    try:
        response = requests.get(f"{API_URL}/expenses/?limit=50", headers=headers)
        if response.status_code == 200:
            return response.json()
    except:
        pass
    return []

def delete_expense_api(token, expense_id):
    """Deletes an expense item."""
    headers = {"Authorization": f"Bearer {token}"}
    try:
        
        response = requests.delete(f"{API_URL}/expenses/{expense_id}", headers=headers)
        return response.status_code == 204
    except:
        return False




if 'jwt_token' not in st.session_state:
    st.session_state['jwt_token'] = None


if st.session_state['jwt_token'] is None:
    st.title("🔐 FastFinance Login")
    
    col1, col2 = st.columns(2)

    with col1:
        st.markdown('### Welcome!')
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")

        if st.button("Sign In"):
            if not username or not password:
                st.warning("Please enter both username and password.")
            else:
                token_data = login(username, password)
                if token_data:
                    st.success("Login Successful!")
                    st.session_state['jwt_token'] = token_data['access_token']
                    st.rerun()
                else:
                    st.error("Invalid username or password.")


else:
   
    with st.sidebar:
        st.header("Menu")
        
        
        page = st.radio("Go to:", ["Dashboard 📊", "Expense Management 💸"])

        st.divider()
        st.write("Logged in safely ✅")

        if st.button("Logout 🚪"):
            st.session_state['jwt_token'] = None
            st.rerun()

    
    if page == "Dashboard 📊":
        data = get_dashboard_data(st.session_state['jwt_token'])

        if data == "UNAUTHORIZED":
            st.error("Your session has expired. Please log in again.")
            st.session_state['jwt_token'] = None
            st.rerun()

        elif data:
            st.title("📊 Financial Overview")
            st.markdown("Here is your financial health at a glance.")
            st.divider()

            
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Total Assets", f"${data['total_balance']}")
            c2.metric("Monthly Income", f"${data['monthly_income']}")
            c3.metric("Monthly Expense", f"${data['monthly_expense']}", delta_color="inverse")
            c4.metric("Cash Flow", f"${data['cash_flow']}")

            st.divider()

            col_left, col_right = st.columns([2, 1])

            
            with col_left:
                st.subheader("Recent Activity")
                df_logs = pd.DataFrame(data['last_activities'])

                if not df_logs.empty:
                    display_df = df_logs[['action', 'details', 'timestamp']]
                    display_df.columns = ["Action", "Details", "Date"]
                    st.dataframe(display_df, use_container_width=True, hide_index=True)
                else:
                    st.info("No recent activities found.")
            
            
            with col_right:
                st.subheader("Income vs Expense")
                
                
                inc = float(data['monthly_income'] or 0)
                exp = float(data['monthly_expense'] or 0)

                chart_data = {
                    "Type": ["Income", "Expense"],
                    "Amount": [inc, exp]
                }
                
                fig = px.pie(
                    chart_data, 
                    values='Amount', 
                    names="Type", 
                    hole=0.4,
                    color='Type',
                    color_discrete_map={'Income':'#4CAF50', 'Expense':'#EF5350'}
                )
               
                st.plotly_chart(fig, use_container_width=True)

    #
    elif page == "Expense Management 💸":
        st.title("💸 Expense List & Refund")
        st.info("ℹ️ If you delete an expense, the amount will be automatically **refunded** to your account.")

        expenses = get_expenses(st.session_state['jwt_token'])

        if expenses:
            for exp in expenses:
                with st.container(border=True):
                    c1, c2, c3 = st.columns([3, 1, 1])

                    with c1:
                        st.subheader(exp['title'])
                        st.caption(f"📅 {exp['date']}")

                    with c2:
                        
                        st.write(f"**${exp['amount']}**")
                    
                    with c3:
                        
                        if st.button("Delete 🗑️", key=f"del_{exp['id']}", type="primary"):
                            success = delete_expense_api(st.session_state['jwt_token'], exp['id'])
                            
                            if success:
                                st.success("Deleted and Refunded! 💰") 
                                time.sleep(1.5) 
                                st.rerun()      
                            else:
                                st.error("Could not be deleted.")
        else:
            st.warning("There are no expense records yet.")