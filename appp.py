import streamlit as st
import pandas as pd
from datetime import datetime
import os
import time
import matplotlib.pyplot as plt
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="RapidResponse - Incident Management",
    layout="wide",
    page_icon="🚨",
    initial_sidebar_state="expanded"
)

# ---------------- SESSION STATE ----------------
if "admin_authenticated" not in st.session_state:
    st.session_state.admin_authenticated = False

# ---------------- ENHANCED STYLING ----------------
st.markdown("""
<style>
/* Main App Styling */
.stApp {
    background: linear-gradient(135deg, #0f0c29 0%, #302b63 50%, #24243e 100%);
    color: #ffffff;
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
}

/* Sidebar Styling */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #1a1a2e 0%, #16213e 100%) !important;
    border-right: 1px solid rgba(255, 255, 255, 0.1);
}

[data-testid="stSidebar"] .stRadio {
    background: rgba(255, 255, 255, 0.05);
    padding: 15px;
    border-radius: 10px;
    border: 1px solid rgba(255, 255, 255, 0.1);
}

/* Header Styling */
.main-header {
    background: linear-gradient(90deg, rgba(255, 75, 75, 0.2), rgba(255, 65, 108, 0.1));
    padding: 1.5rem;
    border-radius: 15px;
    margin-bottom: 2rem;
    border-left: 5px solid #FF4B4B;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
}

/* Card Styling */
.custom-card {
    background: rgba(255, 255, 255, 0.05);
    backdrop-filter: blur(10px);
    border-radius: 15px;
    padding: 20px;
    border: 1px solid rgba(255, 255, 255, 0.1);
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.2);
    transition: transform 0.3s ease, box-shadow 0.3s ease;
}

.custom-card:hover {
    transform: translateY(-5px);
    box-shadow: 0 12px 40px rgba(255, 75, 75, 0.3);
}

/* Button Styling */
.stButton > button {
    background: linear-gradient(45deg, #FF4B4B, #FF416C) !important;
    color: white !important;
    border: none !important;
    padding: 12px 28px !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    font-size: 16px !important;
    transition: all 0.3s ease !important;
    box-shadow: 0 4px 15px rgba(255, 75, 75, 0.3) !important;
}

.stButton > button:hover {
    transform: translateY(-3px) !important;
    box-shadow: 0 8px 25px rgba(255, 75, 75, 0.4) !important;
}

/* Input Field Styling */
.stTextInput > div > div > input,
.stSelectbox > div > div > select,
.stTextArea > div > div > textarea {
    background: rgba(255, 255, 255, 0.07) !important;
    border: 1px solid rgba(255, 255, 255, 0.2) !important;
    color: white !important;
    border-radius: 10px !important;
    padding: 12px !important;
    font-size: 16px !important;
}

.stTextInput > div > div > input:focus,
.stSelectbox > div > div > select:focus,
.stTextArea > div > div > textarea:focus {
    border-color: #FF4B4B !important;
    box-shadow: 0 0 0 2px rgba(255, 75, 75, 0.2) !important;
}

/* Metric Card Styling */
.metric-card {
    background: linear-gradient(135deg, rgba(255, 75, 75, 0.1), rgba(255, 65, 108, 0.05));
    border-radius: 15px;
    padding: 20px;
    border: 1px solid rgba(255, 75, 75, 0.2);
    text-align: center;
}

.metric-value {
    font-size: 2.5rem;
    font-weight: 800;
    background: linear-gradient(45deg, #FF4B4B, #FFAA4B);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin: 10px 0;
}

.metric-label {
    font-size: 0.9rem;
    color: #a0a0c0;
    text-transform: uppercase;
    letter-spacing: 1px;
}

/* Data Table Styling */
.dataframe {
    background: rgba(255, 255, 255, 0.05) !important;
    border-radius: 10px !important;
    border: 1px solid rgba(255, 255, 255, 0.1) !important;
}

/* Custom Scrollbar */
::-webkit-scrollbar {
    width: 8px;
    height: 8px;
}

::-webkit-scrollbar-track {
    background: rgba(255, 255, 255, 0.05);
    border-radius: 4px;
}

::-webkit-scrollbar-thumb {
    background: linear-gradient(45deg, #FF4B4B, #FF416C);
    border-radius: 4px;
}

/* Animation */
@keyframes fadeIn {
    from { opacity: 0; transform: translateY(20px); }
    to { opacity: 1; transform: translateY(0); }
}

.animated {
    animation: fadeIn 0.6s ease-out;
}

/* Status Badges */
.status-badge {
    padding: 5px 15px;
    border-radius: 20px;
    font-size: 0.8rem;
    font-weight: 600;
    display: inline-block;
}

.status-pending {
    background: rgba(255, 180, 0, 0.2);
    color: #FFB400;
    border: 1px solid rgba(255, 180, 0, 0.3);
}

.status-in-progress {
    background: rgba(0, 150, 255, 0.2);
    color: #0096FF;
    border: 1px solid rgba(0, 150, 255, 0.3);
}

.status-resolved {
    background: rgba(0, 200, 83, 0.2);
    color: #00C853;
    border: 1px solid rgba(0, 200, 83, 0.3);
}

/* Priority Tags */
.priority-tag {
    padding: 5px 12px;
    border-radius: 12px;
    font-size: 0.8rem;
    font-weight: 600;
    display: inline-block;
}

.priority-critical {
    background: rgba(255, 0, 0, 0.2);
    color: #FF0000;
    border: 1px solid rgba(255, 0, 0, 0.3);
}

.priority-high {
    background: rgba(255, 75, 75, 0.2);
    color: #FF4B4B;
    border: 1px solid rgba(255, 75, 75, 0.3);
}

.priority-medium {
    background: rgba(255, 170, 75, 0.2);
    color: #FFAA4B;
    border: 1px solid rgba(255, 170, 75, 0.3);
}

.priority-low {
    background: rgba(76, 175, 80, 0.2);
    color: #4CAF50;
    border: 1px solid rgba(76, 175, 80, 0.3);
}
</style>
""", unsafe_allow_html=True)

# ---------------- DATA HANDLING ----------------
DATA_FILE = "incidents.csv"
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "rapid123"

def load_data():
    if not os.path.exists(DATA_FILE) or os.stat(DATA_FILE).st_size == 0:
        df = pd.DataFrame(columns=[
            "ID", "Name", "Category", "Priority",
            "Description", "Status", "Timestamp"
        ])
        df.to_csv(DATA_FILE, index=False)
        return df
    return pd.read_csv(DATA_FILE)

def save_data(df):
    df.to_csv(DATA_FILE, index=False)

# ---------------- SIDEBAR ----------------
with st.sidebar:
    # Logo and Title
    st.markdown("""
    <div style="text-align: center; padding: 20px 0;">
        <h1 style="color: #FF4B4B; font-size: 2.5rem; margin-bottom: 0;">🚨</h1>
        <h2 style="color: white; margin-top: 0;">RapidResponse</h2>
        <p style="color: #a0a0c0; font-size: 0.9rem;">Incident Management System</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Role Selection
    role = st.radio(
        "👤 **SELECT ROLE**",
        ["User", "Admin"],
        index=0,
        key="role_selector"
    )
    
    st.markdown("---")
    
    # Quick Actions
    if role == "User":
        st.markdown("### ⚡ Quick Actions")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("📝 New", use_container_width=True):
                st.rerun()
        with col2:
            if st.button("🔄 Refresh", use_container_width=True):
                st.rerun()
    else:
        st.markdown("### ⚙️ Admin Tools")
        if st.button("🔄 Refresh Dashboard", use_container_width=True):
            st.rerun()
    
    st.markdown("---")
    
    # System Info
    df = load_data()
    st.markdown("### 📊 Quick Stats")
    st.markdown(f"**Total Incidents:** {len(df)}")
    st.markdown(f"**Pending:** {len(df[df['Status'] == 'Pending'])}")
    st.markdown(f"**Resolved:** {len(df[df['Status'] == 'Resolved'])}")

# ================= USER INTERFACE =================
if role == "User":
    # Header
    st.markdown("""
    <div class="main-header animated">
        <h1 style="margin: 0; color: white;">📝 Report an Incident</h1>
        <p style="margin: 0; color: #a0a0c0; font-size: 1.1rem;">
            Quickly report any incident for immediate attention
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Main Form
    with st.container():
        # Put the entire form across both columns so submit button is inside the form
        with st.form("incident_form", clear_on_submit=True):
            col1, col2 = st.columns([1, 1], gap="large")

            with col1:
                st.markdown('<div class="custom-card">', unsafe_allow_html=True)
                st.markdown("### 🔍 Incident Details")
                name = st.text_input(
                    "👤 **Your Name**",
                    placeholder="Enter your full name",
                    help="Your name for reference"
                )

                category = st.selectbox(
                    "📁 **Category**",
                    ["Medical", "Safety", "Infrastructure", "Harassment", "Other"],
                    help="Select the incident category"
                )

                priority = st.selectbox(
                    "⚠️ **Priority Level**",
                    ["Low", "Medium", "High", "Critical"],
                    help="Select the urgency level"
                )

                st.markdown("</div>", unsafe_allow_html=True)

            with col2:
                st.markdown('<div class="custom-card">', unsafe_allow_html=True)
                st.markdown("### 📄 Detailed Description")
                description = st.text_area(
                    "✍️ **Describe the incident**",
                    placeholder="Provide detailed information about the incident...\n\n• What happened?\n• When did it occur?\n• Who was involved?\n• Any immediate risks?",
                    height=180,
                    help="Be as detailed as possible for better response"
                )

                st.markdown("</div>", unsafe_allow_html=True)

            # Submit and Clear Buttons (inside the form)
            submit_col, _, cancel_col = st.columns([1.5, 2, 1])
            with submit_col:
                submit = st.form_submit_button(
                    "🚀 **Submit Incident**",
                    use_container_width=True,
                    type="primary"
                )
            with cancel_col:
                if st.form_submit_button("🗑️ Clear", use_container_width=True):
                    st.rerun()
    
    # Handle Form Submission
    if submit:
        if name.strip() and description.strip():
            df = load_data()
            new_id = len(df) + 1 if not df.empty else 1
            
            new_row = {
                "ID": new_id,
                "Name": name.strip(),
                "Category": category,
                "Priority": priority,
                "Description": description.strip(),
                "Status": "Pending",
                "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            
            df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
            save_data(df)
            
            # Success Animation
            st.balloons()
            st.markdown("""
            <div style="text-align: center; padding: 30px; background: linear-gradient(135deg, rgba(0,200,83,0.1), rgba(0,150,136,0.1)); border-radius: 15px; border: 1px solid rgba(0,200,83,0.3);">
                <h2 style="color: #00C853;">✅ Incident Reported Successfully!</h2>
                <p style="color: #a0a0c0;">Your incident (ID: #{}) has been logged and will be reviewed shortly.</p>
                <p style="color: #FFAA4B; font-size: 0.9rem;">You will receive updates on the status.</p>
            </div>
            """.format(new_id), unsafe_allow_html=True)
            
            time.sleep(2)
            st.rerun()
        else:
            st.error("❌ **Please fill in all required fields**")

# ================= ADMIN INTERFACE =================
else:
    # Authentication Check
    if not st.session_state.admin_authenticated:
        # Login Page
        st.markdown("""
        <div class="main-header animated" style="max-width: 600px; margin: 0 auto;">
            <div style="text-align: center;">
                <h1 style="color: white; margin-bottom: 10px;">🔐 Admin Portal</h1>
                <p style="color: #a0a0c0;">Secure access to incident management dashboard</p>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Login Form
        with st.container():
            col1, col2, col3 = st.columns([1, 2, 1])
            with col2:
                with st.form("login_form"):
                    st.markdown('<div class="custom-card">', unsafe_allow_html=True)
                    st.markdown("### Administrator Login")
                    
                    username = st.text_input(
                        "👤 **Username**",
                        placeholder="Enter admin username"
                    )
                    
                    password = st.text_input(
                        "🔑 **Password**",
                        type="password",
                        placeholder="Enter admin password"
                    )
                    
                    login_button = st.form_submit_button(
                        "🚪 **Login to Dashboard**",
                        use_container_width=True,
                        type="primary"
                    )
                    
                    st.markdown("</div>", unsafe_allow_html=True)
                    
                    if login_button:
                        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
                            st.session_state.admin_authenticated = True
                            st.success("✅ **Access granted! Redirecting...**")
                            time.sleep(1)
                            st.rerun()
                        else:
                            st.error("❌ **Invalid credentials. Please try again.**")
    
    else:
        # Admin Dashboard
        df = load_data()
        
        # Dashboard Header
        st.markdown("""
        <div class="main-header animated">
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <div>
                    <h1 style="margin: 0; color: white;">📊 Incident Dashboard</h1>
                    <p style="margin: 0; color: #a0a0c0;">Real-time monitoring and management</p>
                </div>
                <div>
                    <button onclick="window.location.reload()" style="
                        background: rgba(255, 75, 75, 0.2);
                        border: 1px solid rgba(255, 75, 75, 0.3);
                        color: #FF4B4B;
                        padding: 8px 20px;
                        border-radius: 8px;
                        cursor: pointer;
                        font-weight: 600;
                    ">🔄 Live Refresh</button>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Metrics Cards
        st.markdown("### 📈 Overview Metrics")
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.markdown("""
            <div class="metric-card">
                <p class="metric-label">Total Incidents</p>
                <p class="metric-value">{}</p>
                <p style="color: #a0a0c0; font-size: 0.9rem;">All time reports</p>
            </div>
            """.format(len(df)), unsafe_allow_html=True)
        
        with col2:
            critical_count = len(df[df["Priority"] == "Critical"])
            st.markdown("""
            <div class="metric-card">
                <p class="metric-label">Critical</p>
                <p class="metric-value" style="color: #FF0000 !important;">{}</p>
                <p style="color: #a0a0c0; font-size: 0.9rem;">Require immediate action</p>
            </div>
            """.format(critical_count), unsafe_allow_html=True)
        
        with col3:
            resolved_count = len(df[df["Status"] == "Resolved"])
            st.markdown("""
            <div class="metric-card">
                <p class="metric-label">Resolved</p>
                <p class="metric-value" style="color: #00C853 !important;">{}</p>
                <p style="color: #a0a0c0; font-size: 0.9rem;">Successfully handled</p>
            </div>
            """.format(resolved_count), unsafe_allow_html=True)
        
        with col4:
            pending_count = len(df[df["Status"] == "Pending"])
            st.markdown("""
            <div class="metric-card">
                <p class="metric-label">Pending</p>
                <p class="metric-value" style="color: #FFB400 !important;">{}</p>
                <p style="color: #a0a0c0; font-size: 0.9rem;">Awaiting action</p>
            </div>
            """.format(pending_count), unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Data Management Section
        col1, col2 = st.columns([2, 1], gap="large")
        
        with col1:
            st.markdown('<div class="custom-card">', unsafe_allow_html=True)
            st.markdown("### 📋 All Incidents")
            
            if not df.empty:
                # Format the dataframe with colors
                def color_status(val):
                    if val == "Pending":
                        return 'background-color: rgba(255, 180, 0, 0.2); color: #FFB400'
                    elif val == "In Progress":
                        return 'background-color: rgba(0, 150, 255, 0.2); color: #0096FF'
                    elif val == "Resolved":
                        return 'background-color: rgba(0, 200, 83, 0.2); color: #00C853'
                    return ''
                
                def color_priority(val):
                    if val == "Critical":
                        return 'background-color: rgba(255, 0, 0, 0.2); color: #FF0000; font-weight: bold'
                    elif val == "High":
                        return 'background-color: rgba(255, 75, 75, 0.2); color: #FF4B4B'
                    elif val == "Medium":
                        return 'background-color: rgba(255, 170, 75, 0.2); color: #FFAA4B'
                    elif val == "Low":
                        return 'background-color: rgba(76, 175, 80, 0.2); color: #4CAF50'
                    return ''
                
                styled_df = df.style.applymap(color_status, subset=['Status'])\
                                  .applymap(color_priority, subset=['Priority'])
                
                st.dataframe(
                    styled_df,
                    use_container_width=True,
                    height=400,
                    hide_index=True
                )
            else:
                st.info("📭 **No incidents reported yet.**")
            
            st.markdown("</div>", unsafe_allow_html=True)
        
        with col2:
            st.markdown('<div class="custom-card">', unsafe_allow_html=True)
            st.markdown("### 🛠️ Manage Incident")
            
            if not df.empty:
                incident_id = st.selectbox(
                    "**Select Incident ID**",
                    df["ID"].tolist(),
                    help="Select an incident to update"
                )
                
                new_status = st.selectbox(
                    "**Update Status**",
                    ["Pending", "In Progress", "Resolved"],
                    help="Select new status for the incident"
                )
                
                if st.button("🔄 **Update Status**", use_container_width=True):
                    df.loc[df["ID"] == incident_id, "Status"] = new_status
                    save_data(df)
                    
                    # Show success message
                    st.success(f"✅ **Incident #{incident_id} updated to {new_status}**")
                    
                    # Add a nice animation
                    st.markdown("""
                    <script>
                    document.querySelector('.stSuccess').animate([
                        { transform: 'scale(1)' },
                        { transform: 'scale(1.05)' },
                        { transform: 'scale(1)' }
                    ], {
                        duration: 500,
                        iterations: 1
                    });
                    </script>
                    """, unsafe_allow_html=True)
                    
                    time.sleep(1)
                    st.rerun()
            
            st.markdown("---")
            
            # Export Data
            if st.button("📥 **Export Data**", use_container_width=True):
                csv = df.to_csv(index=False)
                st.download_button(
                    label="⬇️ Download CSV",
                    data=csv,
                    file_name=f"incidents_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv",
                    use_container_width=True
                )
            
            # Logout Button
            if st.button("🚪 **Logout**", use_container_width=True):
                st.session_state.admin_authenticated = False
                st.rerun()
            
            st.markdown("</div>", unsafe_allow_html=True)
        
        # Visualizations
        st.markdown("---")
        st.markdown("### 📊 Analytics & Insights")
        
        if not df.empty:
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown('<div class="custom-card">', unsafe_allow_html=True)
                st.markdown("#### 📈 Status Distribution")
                
                # Create pie chart
                fig1 = go.Figure(data=[go.Pie(
                    labels=df["Status"].value_counts().index,
                    values=df["Status"].value_counts().values,
                    hole=.3,
                    marker_colors=['#FFB400', '#0096FF', '#00C853']
                )])
                
                fig1.update_layout(
                    plot_bgcolor='rgba(0,0,0,0)',
                    paper_bgcolor='rgba(0,0,0,0)',
                    font_color='white',
                    showlegend=True,
                    height=400
                )
                
                st.plotly_chart(fig1, use_container_width=True)
                st.markdown("</div>", unsafe_allow_html=True)
            
            with col2:
                st.markdown('<div class="custom-card">', unsafe_allow_html=True)
                st.markdown("#### 📊 Priority Analysis")
                
                # Create bar chart
                priority_counts = df["Priority"].value_counts().reindex(["Critical", "High", "Medium", "Low"])
                
                fig2 = go.Figure(data=[go.Bar(
                    x=priority_counts.index,
                    y=priority_counts.values,
                    marker_color=['#FF0000', '#FF4B4B', '#FFAA4B', '#4CAF50']
                )])
                
                fig2.update_layout(
                    plot_bgcolor='rgba(0,0,0,0)',
                    paper_bgcolor='rgba(0,0,0,0)',
                    font_color='white',
                    xaxis_title="Priority Level",
                    yaxis_title="Count",
                    height=400
                )
                
                st.plotly_chart(fig2, use_container_width=True)
                st.markdown("</div>", unsafe_allow_html=True)
            
            # Recent Activity
            st.markdown("### ⏰ Recent Activity")
            recent_incidents = df.sort_values("Timestamp", ascending=False).head(5)
            
            for _, row in recent_incidents.iterrows():
                status_class = f"status-{row['Status'].lower().replace(' ', '-')}"
                priority_class = f"priority-{row['Priority'].lower()}"
                
                st.markdown(f"""
                <div style="background: rgba(255,255,255,0.03); padding: 15px; border-radius: 10px; margin-bottom: 10px; border-left: 4px solid #FF4B4B;">
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <div>
                            <strong style="color: white;">Incident #{row['ID']}: {row['Category']}</strong>
                            <p style="margin: 5px 0; color: #a0a0c0; font-size: 0.9rem;">{row['Description'][:100]}...</p>
                        </div>
                        <div style="text-align: right;">
                            <span class="status-badge {status_class}">{row['Status']}</span>
                            <span class="priority-tag {priority_class}">{row['Priority']}</span>
                            <p style="margin: 5px 0 0 0; color: #888; font-size: 0.8rem;">{row['Timestamp']}</p>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)