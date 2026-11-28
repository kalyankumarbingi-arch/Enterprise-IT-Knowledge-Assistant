
import sys
import sqlite3
import html
from pathlib import Path

# ==================================================
# PROJECT PATH
# ==================================================

BASE_DIR = Path(__file__).resolve().parent
SRC_DIR = BASE_DIR / "SRC"

sys.path.insert(0, str(SRC_DIR))

# ==================================================
# STREAMLIT
# ==================================================

import streamlit as st

# ==================================================
# AUTH IMPORTS
# ==================================================

from auth import (
    register_user,
    login_user,
    reset_password,
    get_pending_users,
    get_all_employees,
    approve_employee,
    reject_employee,
    block_employee,
    unblock_employee,
    remove_employee,
    get_archived_employees,
    mark_archive_permanently_deleted,
    initialize_employee_archive,
)

# ==================================================
# DOCUMENT IMPORTS
# ==================================================

from document_upload import (
    upload_pdf,
    upload_personal_pdf,
    list_company_pdfs,
    delete_company_pdf,
    list_personal_pdfs,
    delete_personal_pdf,
    permanently_delete_archived_personal_data,
)

# ==================================================
# CHAT HISTORY IMPORTS
# ==================================================

from chat_history import (
    initialize_database,
    create_conversation,
    save_message,
    get_conversations,
    get_messages,
    update_conversation_title,
    delete_conversation,
    permanently_delete_archived_employee_chats,
)

# ==================================================
# RAG IMPORT
# ==================================================

from rag_pipeline import generate_answer

# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Enterprise IT Knowledge Assistant",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==================================================
# CUSTOM CSS
# ==================================================

st.markdown("""
<style>
/* ==================================================
   GLOBAL LIGHT THEME - HIGH CONTRAST
   ================================================== */
:root {
    color-scheme: light;
}

.stApp,
[data-testid="stAppViewContainer"],
[data-testid="stMain"],
[data-testid="stMainBlockContainer"] {
    background: #F4F7FC !important;
    color: #172B4D !important;
}

[data-testid="stSidebar"] {
    background: #0B1F44 !important;
}
[data-testid="stSidebar"] * {
    color: #FFFFFF !important;
}
[data-testid="stSidebar"] button {
    background: #1677FF !important;
    border: 0 !important;
    border-radius: 9px !important;
}
[data-testid="stSidebar"] button:hover {
    background: #0B5ED7 !important;
}

/* Main page text */
.main h1, .main h2, .main h3, .main h4,
.main p, .main label, .main li,
.main [data-testid="stMarkdownContainer"],
.main [data-testid="stText"] {
    color: #172B4D !important;
}
.main small, .main [data-testid="stCaptionContainer"] {
    color: #526581 !important;
}

/* Header banner keeps white title and subtitle */
.main h1 {
    color: #102A5C !important;
}
.main div[style*="linear-gradient"] h1,
.main div[style*="linear-gradient"] p {
    color: #FFFFFF !important;
}

/* Buttons */
.stButton > button, .stDownloadButton > button,
[data-testid="stFormSubmitButton"] > button {
    background: #1677FF !important;
    color: #FFFFFF !important;
    border: 1px solid #1677FF !important;
    border-radius: 9px !important;
    font-weight: 600 !important;
}
.stButton > button:hover, .stDownloadButton > button:hover,
[data-testid="stFormSubmitButton"] > button:hover {
    background: #0B5ED7 !important;
    color: #FFFFFF !important;
    border-color: #0B5ED7 !important;
}

/* Inputs and select controls */
.stTextInput input, .stTextArea textarea,
[data-baseweb="input"] input,
[data-baseweb="textarea"] textarea,
[data-baseweb="select"] > div,
[data-testid="stNumberInput"] input {
    background: #FFFFFF !important;
    color: #172B4D !important;
    border: 1px solid #C8D4E5 !important;
    border-radius: 8px !important;
    -webkit-text-fill-color: #172B4D !important;
}
input::placeholder, textarea::placeholder {
    color: #718096 !important;
    opacity: 1 !important;
}

/* Info, success, warning and error messages */
[data-testid="stAlert"] {
    background: #FFFFFF !important;
    border: 1px solid #D7E1EF !important;
    border-radius: 9px !important;
}
[data-testid="stAlert"] p,
[data-testid="stAlert"] div,
[data-testid="stAlert"] span {
    color: #243B5A !important;
}

/* File uploader */
[data-testid="stFileUploader"] section,
[data-testid="stFileUploader"] [data-testid="stFileUploaderDropzone"] {
    background: #FFFFFF !important;
    border: 1px dashed #8AA7CC !important;
    border-radius: 10px !important;
}
[data-testid="stFileUploader"] * {
    color: #243B5A !important;
}
[data-testid="stFileUploader"] button {
    background: #1677FF !important;
    color: #FFFFFF !important;
}

/* Chat composer */
[data-testid="stChatInput"] textarea,
[data-testid="stChatInput"] [data-baseweb="textarea"] {
    background: #FFFFFF !important;
    color: #172B4D !important;
    -webkit-text-fill-color: #172B4D !important;
}
[data-testid="stChatInput"] {
    background: #F4F7FC !important;
}

/* Cards, metrics, expanders, tables */
[data-testid="stMetric"], [data-testid="stExpander"],
[data-testid="stDataFrame"], [data-testid="stTable"] {
    background: #FFFFFF !important;
    color: #172B4D !important;
    border-radius: 10px !important;
    border: 1px solid #DCE5F0 !important;
}
[data-testid="stMetric"] * , [data-testid="stExpander"] *,
[data-testid="stDataFrame"] * {
    color: #172B4D !important;
}

/* Chat messages - force readable assistant and user answer text */
[data-testid="stChatMessage"] {
    background: #FFFFFF !important;
    color: #102A5C !important;
    border: 1px solid #D6E0EE !important;
    border-radius: 10px !important;
}
[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"],
[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] *,
[data-testid="stChatMessage"] p,
[data-testid="stChatMessage"] span,
[data-testid="stChatMessage"] div,
[data-testid="stChatMessage"] li,
[data-testid="stChatMessage"] ul,
[data-testid="stChatMessage"] ol,
[data-testid="stChatMessage"] strong,
[data-testid="stChatMessage"] em,
[data-testid="stChatMessage"] h1,
[data-testid="stChatMessage"] h2,
[data-testid="stChatMessage"] h3,
[data-testid="stChatMessage"] h4,
[data-testid="stChatMessage"] blockquote {
    color: #102A5C !important;
    -webkit-text-fill-color: #102A5C !important;
    opacity: 1 !important;
}
[data-testid="stChatMessage"] a {
    color: #075FCB !important;
    -webkit-text-fill-color: #075FCB !important;
}
[data-testid="stChatMessage"] pre,
[data-testid="stChatMessage"] code {
    background: #F0F4FA !important;
    color: #102A5C !important;
    -webkit-text-fill-color: #102A5C !important;
}
[data-testid="stChatMessage"] table,
[data-testid="stChatMessage"] th,
[data-testid="stChatMessage"] td {
    color: #102A5C !important;
    -webkit-text-fill-color: #102A5C !important;
    border-color: #CBD7E6 !important;
}
[data-testid="stChatMessage"] th {
    background: #E7EEF8 !important;
}
[data-testid="stChatMessage"] td {
    background: #FFFFFF !important;
}

/* ==================================================
   EXTRA VISIBILITY FIXES FOR ALL APP PAGES
   ================================================== */

/* Header banner: force white title/subtitle */
.app-header, .app-header h1, .app-header p,
[data-testid="stMain"] .app-header * {
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
}
.app-header h1 {
    font-size: clamp(24px, 3vw, 34px) !important;
    font-weight: 800 !important;
}

/* Main content and all normal text */
[data-testid="stMain"] {
    color: #172B4D !important;
}
[data-testid="stMain"] p,
[data-testid="stMain"] li,
[data-testid="stMain"] label,
[data-testid="stMain"] [data-testid="stMarkdownContainer"],
[data-testid="stMain"] [data-testid="stText"] {
    color: #243B5A !important;
}
[data-testid="stMain"] h1,
[data-testid="stMain"] h2,
[data-testid="stMain"] h3,
[data-testid="stMain"] h4,
[data-testid="stMain"] h5 {
    color: #102A5C !important;
}

/* All input widgets, including password, date, number and text areas */
[data-testid="stTextInput"] input,
[data-testid="stTextArea"] textarea,
[data-testid="stNumberInput"] input,
[data-testid="stDateInput"] input,
[data-testid="stTimeInput"] input,
[data-baseweb="input"] input,
[data-baseweb="textarea"] textarea {
    background-color: #FFFFFF !important;
    color: #172B4D !important;
    -webkit-text-fill-color: #172B4D !important;
    caret-color: #172B4D !important;
}
[data-testid="stTextInput"] input::placeholder,
[data-testid="stTextArea"] textarea::placeholder,
[data-testid="stChatInput"] textarea::placeholder {
    color: #718096 !important;
    -webkit-text-fill-color: #718096 !important;
    opacity: 1 !important;
}

/* Selectbox, multiselect and dropdown menu */
[data-testid="stSelectbox"] *,
[data-testid="stMultiSelect"] *,
[data-baseweb="popover"] *,
[data-baseweb="menu"] *,
[data-baseweb="select"] * {
    color: #172B4D !important;
}
[data-baseweb="popover"],
[data-baseweb="menu"] {
    background: #FFFFFF !important;
}

/* Radio buttons, checkboxes, toggles and sliders */
[data-testid="stRadio"] label,
[data-testid="stCheckbox"] label,
[data-testid="stToggle"] label,
[data-testid="stSlider"] label,
[data-testid="stDateInput"] label,
[data-testid="stTimeInput"] label {
    color: #243B5A !important;
}
[data-testid="stRadio"] p,
[data-testid="stCheckbox"] p,
[data-testid="stToggle"] p {
    color: #243B5A !important;
}

/* Tabs */
[data-testid="stTabs"] button,
[data-testid="stTabs"] button p {
    color: #243B5A !important;
    font-weight: 600 !important;
}
[data-testid="stTabs"] button[aria-selected="true"] {
    color: #0B5ED7 !important;
    border-bottom-color: #1677FF !important;
}

/* Alerts and status messages: never dark text on dark backgrounds */
[data-testid="stAlert"],
[data-testid="stAlert"] > div {
    background: #FFFFFF !important;
    color: #243B5A !important;
}
[data-testid="stAlert"] p,
[data-testid="stAlert"] span,
[data-testid="stAlert"] div,
[data-testid="stAlert"] svg {
    color: #243B5A !important;
    fill: #243B5A !important;
}

/* Code blocks and preformatted output */
[data-testid="stCodeBlock"],
[data-testid="stCodeBlock"] pre,
[data-testid="stCodeBlock"] code,
.stCode, pre {
    background: #F0F4FA !important;
    color: #172B4D !important;
}

/* Tables and dataframe text */
[data-testid="stTable"] table,
[data-testid="stDataFrame"] *,
table td, table th {
    color: #172B4D !important;
}
table th {
    background: #E7EEF8 !important;
    font-weight: 700 !important;
}
table td {
    background: #FFFFFF !important;
}

/* Expander heading and content */
[data-testid="stExpander"] summary,
[data-testid="stExpander"] summary span,
[data-testid="stExpander"] details,
[data-testid="stExpander"] p {
    color: #172B4D !important;
}

/* Chat area and fixed bottom composer */
[data-testid="stChatInput"],
[data-testid="stBottom"],
[data-testid="stBottom"] > div {
    background: #F4F7FC !important;
}
[data-testid="stChatInput"] textarea,
[data-testid="stChatInput"] textarea:focus {
    background: #FFFFFF !important;
    color: #172B4D !important;
    -webkit-text-fill-color: #172B4D !important;
    border: 1px solid #C8D4E5 !important;
}
[data-testid="stChatMessage"] p,
[data-testid="stChatMessage"] div,
[data-testid="stChatMessage"] span {
    color: #102A5C !important;
    -webkit-text-fill-color: #102A5C !important;
}

/* File uploader helper text and upload button */
[data-testid="stFileUploader"] small,
[data-testid="stFileUploader"] p,
[data-testid="stFileUploader"] span {
    color: #243B5A !important;
}
[data-testid="stFileUploader"] button {
    background: #1677FF !important;
    color: #FFFFFF !important;
}
[data-testid="stFileUploader"] button * {
    color: #FFFFFF !important;
}

/* Footer */
[data-testid="stMain"] .app-footer {
    color: #526581 !important;
}

/* Sidebar stays dark with readable white text */
[data-testid="stSidebar"],
[data-testid="stSidebar"] section {
    background: #0B1F44 !important;
}
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] small {
    color: #FFFFFF !important;
}
[data-testid="stSidebar"] button,
[data-testid="stSidebar"] button p,
[data-testid="stSidebar"] button span {
    color: #FFFFFF !important;
}

/* ==================================================
   FINAL READABILITY OVERRIDES
   Scoped to preserve the existing blue/white theme.
   ================================================== */
[data-testid="stMain"] p,
[data-testid="stMain"] li,
[data-testid="stMain"] label {
    font-size: 17px !important;
    line-height: 1.6 !important;
}
[data-testid="stMain"] h1 { font-size: 36px !important; }
[data-testid="stMain"] h2 { font-size: 30px !important; }
[data-testid="stMain"] h3 { font-size: 24px !important; }

/* Keep the custom gradient header white. */
[data-testid="stMain"] .app-header h1,
[data-testid="stMain"] .app-header p,
[data-testid="stMain"] .app-header * {
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
}

/* Inputs and chat composer */
[data-testid="stTextInput"] input,
[data-testid="stTextArea"] textarea,
[data-testid="stNumberInput"] input,
[data-testid="stDateInput"] input,
[data-testid="stTimeInput"] input,
[data-testid="stChatInput"] textarea {
    font-size: 17px !important;
}

/* Main-area buttons */
[data-testid="stMain"] .stButton > button,
[data-testid="stMain"] .stDownloadButton > button,
[data-testid="stMain"] [data-testid="stFormSubmitButton"] > button {
    font-size: 17px !important;
}

/* Chat answers/questions: readable text without changing card colors. */
[data-testid="stChatMessage"] p,
[data-testid="stChatMessage"] li {
    font-size: 18px !important;
    line-height: 1.7 !important;
}

/* Captions and helper text */
[data-testid="stMain"] [data-testid="stCaptionContainer"],
[data-testid="stMain"] small {
    font-size: 15px !important;
}

/* Sidebar stays dark with white text; only size is adjusted here. */
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] small {
    font-size: 16px !important;
}
[data-testid="stSidebar"] button {
    font-size: 16px !important;
}

/* Keep the app footer readable */

/* ==================================================
   FINAL CONTROL CONTRAST FIX
   ================================================== */
/* All Streamlit buttons: blue background and white text. */
.stButton > button,
.stDownloadButton > button,
[data-testid="stFormSubmitButton"] > button,
[data-testid="stSidebar"] button {
    background-color: #1677FF !important;
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
    border: 1px solid #1677FF !important;
}
.stButton > button *,
.stDownloadButton > button *,
[data-testid="stFormSubmitButton"] > button *,
[data-testid="stSidebar"] button * {
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
}
.stButton > button:hover,
.stDownloadButton > button:hover,
[data-testid="stFormSubmitButton"] > button:hover,
[data-testid="stSidebar"] button:hover {
    background-color: #0B5ED7 !important;
    color: #FFFFFF !important;
    border-color: #0B5ED7 !important;
}

/* Text, password, number, date, time and chat inputs. */
[data-testid="stTextInput"] [data-baseweb="input"],
[data-testid="stNumberInput"] [data-baseweb="input"],
[data-testid="stDateInput"] [data-baseweb="input"],
[data-testid="stTimeInput"] [data-baseweb="input"],
[data-testid="stTextArea"] [data-baseweb="textarea"],
[data-testid="stChatInput"] [data-baseweb="textarea"] {
    background-color: #FFFFFF !important;
    color: #172B4D !important;
}
[data-testid="stTextInput"] input,
[data-testid="stNumberInput"] input,
[data-testid="stDateInput"] input,
[data-testid="stTimeInput"] input,
[data-testid="stTextArea"] textarea,
[data-testid="stChatInput"] textarea {
    background-color: #FFFFFF !important;
    color: #172B4D !important;
    -webkit-text-fill-color: #172B4D !important;
    caret-color: #172B4D !important;
    opacity: 1 !important;
}
[data-testid="stTextInput"] input::placeholder,
[data-testid="stNumberInput"] input::placeholder,
[data-testid="stTextArea"] textarea::placeholder,
[data-testid="stChatInput"] textarea::placeholder {
    color: #718096 !important;
    -webkit-text-fill-color: #718096 !important;
    opacity: 1 !important;
}
/* Password visibility icon area remains readable. */
[data-testid="stTextInput"] button {
    background: #FFFFFF !important;
    color: #172B4D !important;
    border: 0 !important;
}
[data-testid="stTextInput"] button * {
    color: #172B4D !important;
    fill: #172B4D !important;
    -webkit-text-fill-color: #172B4D !important;
}

/* ==================================================
   BROWSER AUTOFILL FIX (Chrome / Edge)
   Prevent saved email/password values from turning inputs dark.
   ================================================== */
[data-testid="stTextInput"] div[data-baseweb="input"] {
    background: #FFFFFF !important;
    background-color: #FFFFFF !important;
}
[data-testid="stTextInput"] input:-webkit-autofill,
[data-testid="stTextInput"] input:-webkit-autofill:hover,
[data-testid="stTextInput"] input:-webkit-autofill:focus,
[data-testid="stTextInput"] input:-webkit-autofill:active,
[data-testid="stNumberInput"] input:-webkit-autofill,
[data-testid="stDateInput"] input:-webkit-autofill,
[data-testid="stTimeInput"] input:-webkit-autofill {
    -webkit-box-shadow: 0 0 0 1000px #FFFFFF inset !important;
    box-shadow: 0 0 0 1000px #FFFFFF inset !important;
    -webkit-text-fill-color: #172B4D !important;
    caret-color: #172B4D !important;
    background-color: #FFFFFF !important;
    color: #172B4D !important;
    transition: background-color 9999s ease-out 0s !important;
}
[data-testid="stTextInput"] input:autofill {
    box-shadow: 0 0 0 1000px #FFFFFF inset !important;
    -webkit-text-fill-color: #172B4D !important;
    background-color: #FFFFFF !important;
    color: #172B4D !important;
}
</style>
""", unsafe_allow_html=True)

# ==================================================
# DATABASE INITIALIZATION
# ==================================================

initialize_database()
initialize_employee_archive()

# ==================================================
# DATABASE PATHS
# ==================================================

DATABASE_DIR = BASE_DIR / "DATABASE"
USERS_DB = DATABASE_DIR / "users.db"

DATABASE_DIR.mkdir(exist_ok=True)

# ==================================================
# SESSION STATE INITIALIZATION
# ==================================================

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "user" not in st.session_state:
    st.session_state.user = None

if "role" not in st.session_state:
    st.session_state.role = None

if "page" not in st.session_state:
    st.session_state.page = "Home"

if "selected_conversation" not in st.session_state:
    st.session_state.selected_conversation = None

if "portal" not in st.session_state:
    st.session_state.portal = None

if "otp_email" not in st.session_state:
    st.session_state.otp_email = None

if "otp_purpose" not in st.session_state:
    st.session_state.otp_purpose = None

if "pending_email" not in st.session_state:
    st.session_state.pending_email = None

if "remove_employee_id" not in st.session_state:
    st.session_state.remove_employee_id = None

if "delete_company_pdf_id" not in st.session_state:
    st.session_state.delete_company_pdf_id = None

if "delete_personal_pdf_name" not in st.session_state:
    st.session_state.delete_personal_pdf_name = None

if "permanent_delete_employee_id" not in st.session_state:
    st.session_state.permanent_delete_employee_id = None

# ==================================================
# APPLICATION HEADER
# ==================================================

def show_header():

    st.markdown(
        """
        <div class="app-header" style="
            background: linear-gradient(90deg, #071B49, #1677FF);
            padding: 25px;
            border-radius: 12px;
            margin-bottom: 20px;
        ">
            <h1 style="
                color: #FFFFFF !important;
                text-align: center;
                margin-bottom: 5px;
            ">
                Enterprise IT Knowledge Assistant
            </h1>
            <p style="
                color: #FFFFFF !important;
                text-align: center;
                font-size: 16px;
            ">
                AI Powered Enterprise Document Assistant
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )


# ==================================================
# HOME PAGE
# ==================================================

def show_home_page():

    show_header()

    st.markdown(
        "### Welcome to Enterprise IT Knowledge Assistant"
    )

    st.write(
        "Access company knowledge, upload documents, "
        "and get answers using AI."
    )

    st.divider()

    col1, col2 = st.columns(2)

    with col1:

        st.subheader("Admin Portal")

        st.write(
            "Manage employees, approve registrations, "
            "upload company documents and manage access."
        )

        if st.button(
            "Admin Login",
            use_container_width=True
        ):

            st.session_state.portal = "admin"
            st.session_state.page = "Login"
            st.rerun()

    with col2:

        st.subheader("Employee Portal")

        st.write(
            "Access company documents, upload personal PDFs "
            "and ask questions using AI."
        )

        if st.button(
            "Employee Login",
            use_container_width=True
        ):

            st.session_state.portal = "employee"
            st.session_state.page = "Login"
            st.rerun()

    st.divider()

    st.info(
        "New employees must register first. "
        "Admin approval is required before login."
    )

# ==================================================
# ACCOUNT STATUS CHECK
# ==================================================

def get_account_status(user_id):

    try:

        connection = sqlite3.connect(USERS_DB)
        cursor = connection.cursor()

        cursor.execute(
            "SELECT role, status FROM users WHERE id = ?",
            (user_id,)
        )

        result = cursor.fetchone()

        connection.close()

        if result:
            return result[0], result[1]

        return None, None

    except Exception as error:

        st.error(f"Account status error: {error}")

        return None, None


# ==================================================
# LOGOUT FUNCTION
# ==================================================

def logout_user():

    st.session_state.logged_in = False
    st.session_state.user = None
    st.session_state.role = None
    st.session_state.page = "Home"
    st.session_state.portal = None
    st.session_state.selected_conversation = None

    st.rerun()


# ==================================================
# ACTIVE SESSION VALIDATION
# ==================================================

def validate_active_session():

    if not st.session_state.logged_in:
        return False

    user = st.session_state.user

    if not user:
        logout_user()
        return False

    user_id = user.get("id")

    role, status = get_account_status(user_id)

    if status is None:
        st.error("Your account is not available.")
        logout_user()
        return False

    if str(status).upper() != "ACTIVE":
        st.warning(
            "Your account is not active. Please contact admin."
        )
        logout_user()
        return False

    st.session_state.role = role

    return True


# ==================================================
# USER INFORMATION
# ==================================================

def get_current_user_id():

    user = st.session_state.user

    if user:
        return user.get("id")

    return None


def get_current_username():

    user = st.session_state.user

    if user:
        return user.get("username", "User")

    return "User"

# ==================================================
# OTP MODULE IMPORT
# ==================================================

from email_otp import (
    send_otp_email,
    verify_otp,
    initialize_otp_database
)

# ==================================================
# OTP DATABASE INITIALIZATION
# ==================================================

initialize_otp_database()

# ==================================================
# LOGIN SESSION VARIABLES
# ==================================================

if "pending_user" not in st.session_state:
    st.session_state.pending_user = None

if "pending_otp_email" not in st.session_state:
    st.session_state.pending_otp_email = None

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if "current_user" not in st.session_state:
    st.session_state.current_user = None

# ==================================================
# PASSWORD RESET SESSION VARIABLES
# ==================================================

if "reset_email" not in st.session_state:
    st.session_state.reset_email = None

if "reset_otp_verified" not in st.session_state:
    st.session_state.reset_otp_verified = False

if "reset_otp_sent" not in st.session_state:
    st.session_state.reset_otp_sent = False

# ==================================================
# LOGIN HELPER FUNCTION
# ==================================================

def complete_login(user):

    st.session_state.logged_in = True
    st.session_state.authenticated = True

    st.session_state.user = user
    st.session_state.current_user = user

    st.session_state.role = user.get("role")

    st.session_state.pending_user = None
    st.session_state.pending_otp_email = None

    st.session_state.page = "Dashboard"

    st.rerun()

# ==================================================
# LOGIN PAGE
# ==================================================

def show_login_page():

    show_header()

    portal = st.session_state.portal

    if portal == "admin":
        st.subheader("Admin Login")
    else:
        st.subheader("Employee Login")

    email = st.text_input(
        "Email Address",
        key="login_email"
    )

    password = st.text_input(
        "Password",
        type="password",
        key="login_password"
    )

    if st.button("Login", use_container_width=True):

        if not email or not password:

            st.warning("Please enter email and password.")

        else:

            try:

                success, result = login_user(
                    email.strip(),
                    password
                )

                if success:

                    user = result

                    if not isinstance(user, dict):
                        st.error("Invalid login response.")
                        return

                    user_role = str(
                        user.get("role", "")
                    ).lower()

                    if portal == "admin" and user_role != "admin":

                        st.error("Admin account required.")

                    elif portal == "employee" and user_role != "employee":

                        st.error("Employee account required.")

                    else:

                        st.session_state.pending_user = user
                        st.session_state.pending_otp_email = email.strip()

                        otp_sent, otp_message = send_otp_email(email.strip())

                        if otp_sent:
                            st.session_state.page = "OTP Verification"
                            st.success(otp_message)
                            st.rerun()
                        else:
                            st.error(otp_message)

                else:

                    st.error(str(result))

            except Exception as error:

                st.error(f"Login error: {error}")

    st.divider()

    col1, col2 = st.columns(2)

    with col1:

        if st.button("New Employee? Register"):

            st.session_state.page = "Register"
            st.rerun()

    with col2:

        if st.button("Forgot Password?"):

            st.session_state.page = "Forgot Password"
            st.rerun()

    if st.button("Back to Home"):

        st.session_state.page = "Home"
        st.rerun()

# ==================================================
# OTP VERIFICATION PAGE
# ==================================================

def show_otp_verification_page():

    show_header()

    st.subheader("Email OTP Verification")

    email = st.session_state.pending_otp_email

    if not email:

        st.error("OTP session expired. Please login again.")

        if st.button("Back to Login"):

            st.session_state.page = "Login"
            st.rerun()

        return

    st.info(f"OTP sent to: {email}")

    entered_otp = st.text_input(
        "Enter 6-digit OTP",
        max_chars=6,
        key="entered_login_otp"
    )

    if st.button("Verify OTP", use_container_width=True):

        if not entered_otp:

            st.warning("Please enter OTP.")

        else:

            try:

                verified, otp_message = verify_otp(
                    email,
                    entered_otp.strip()
                )

                if verified:
                    user = st.session_state.pending_user

                    if user:
                        complete_login(user)
                    else:
                        st.error("Login session expired.")
                else:
                    st.error(otp_message)

            except Exception as error:

                st.error(f"OTP verification error: {error}")

    if st.button("Resend OTP"):

        try:

            sent, message = send_otp_email(email)

            if sent:
                st.success(message)
            else:
                st.error(message)

        except Exception as error:

            st.error(f"OTP resend error: {error}")

    if st.button("Back to Login"):

        st.session_state.pending_user = None
        st.session_state.pending_otp_email = None
        st.session_state.page = "Login"

        st.rerun()


# ==================================================
# EMPLOYEE REGISTRATION PAGE
# ==================================================

def show_register_page():

    show_header()

    st.subheader("New Employee Registration")

    st.info(
        "Register your account. Admin approval is required "
        "before you can access the application."
    )

    username = st.text_input(
        "Full Name",
        key="register_username"
    )

    email = st.text_input(
        "Email Address",
        key="register_email"
    )

    password = st.text_input(
        "Create Password",
        type="password",
        key="register_password"
    )

    confirm_password = st.text_input(
        "Confirm Password",
        type="password",
        key="register_confirm_password"
    )

    st.caption(
        "Use a strong password containing letters and numbers."
    )

    if st.button(
        "Register Account",
        use_container_width=True
    ):

        if not username.strip():

            st.warning("Please enter your name.")

        elif not email.strip():

            st.warning("Please enter your email address.")

        elif not password:

            st.warning("Please create a password.")

        elif len(password) < 8:

            st.warning(
                "Password must contain at least 8 characters."
            )

        elif password != confirm_password:

            st.error("Passwords do not match.")

        else:

            try:

                success, result = register_user(
                    username.strip(),
                    email.strip(),
                    password
                )

                if success:

                    st.success(
                        "Registration submitted successfully!"
                    )

                    st.info(
                        "Your account is pending admin approval. "
                        "You can login after approval."
                    )

                    st.session_state.page = "Login"

                    st.rerun()

                else:

                    st.error(str(result))

            except Exception as error:

                st.error(
                    f"Registration error: {error}"
                )

    st.divider()

    if st.button("Already Registered? Login"):

        st.session_state.page = "Login"

        st.rerun()

    if st.button("Back to Home"):

        st.session_state.page = "Home"

        st.session_state.portal = None

        st.rerun()


# ==================================================
# FORGOT PASSWORD PAGE
# ==================================================

def show_forgot_password_page():

    show_header()

    st.subheader("Forgot Password")

    st.write(
        "Enter your registered email address to receive "
        "an OTP for password reset."
    )

    email = st.text_input(
        "Registered Email",
        key="forgot_email"
    )

    if st.button(
        "Send Reset OTP",
        use_container_width=True
    ):

        if not email.strip():

            st.warning("Please enter your email.")

        else:

            try:

                sent, message = send_otp_email(email.strip())

                if sent:
                    st.session_state.reset_email = email.strip()
                    st.session_state.reset_otp_sent = True
                    st.session_state.reset_otp_verified = False
                    st.session_state.page = "Reset Password"
                    st.success(message)
                    st.rerun()
                else:
                    st.error(message)

            except Exception as error:

                st.error(
                    f"OTP sending error: {error}"
                )

    if st.button("Back to Login"):

        st.session_state.page = "Login"

        st.rerun()


# ==================================================
# RESET PASSWORD PAGE
# ==================================================

def show_reset_password_page():

    show_header()
    st.subheader("Reset Password")

    email = st.session_state.reset_email

    if not email or not st.session_state.reset_otp_sent:
        st.error("Password reset session expired. Please request a new OTP.")
        if st.button("Back to Forgot Password"):
            st.session_state.page = "Forgot Password"
            st.rerun()
        return

    st.info(f"OTP sent to: {email}")

    if not st.session_state.reset_otp_verified:

        entered_otp = st.text_input(
            "Enter 6-digit OTP",
            max_chars=6,
            key="reset_entered_otp"
        )

        if st.button("Verify Reset OTP", use_container_width=True):

            if not entered_otp.strip():
                st.warning("Please enter the OTP.")
            else:
                try:
                    verified, message = verify_otp(
                        email,
                        entered_otp.strip()
                    )

                    if verified:
                        st.session_state.reset_otp_verified = True
                        st.success(message)
                        st.rerun()
                    else:
                        st.error(message)

                except Exception as error:
                    st.error(f"OTP verification error: {error}")

        if st.button("Resend Reset OTP"):
            try:
                sent, message = send_otp_email(email)
                if sent:
                    st.success(message)
                else:
                    st.error(message)
            except Exception as error:
                st.error(f"OTP resend error: {error}")

    else:

        new_password = st.text_input(
            "New Password",
            type="password",
            key="new_reset_password"
        )

        confirm_password = st.text_input(
            "Confirm New Password",
            type="password",
            key="confirm_reset_password"
        )

        if st.button("Update Password", use_container_width=True):

            if not new_password:
                st.warning("Please enter a new password.")
            elif len(new_password) < 8:
                st.warning("Password must contain at least 8 characters.")
            elif new_password != confirm_password:
                st.error("Passwords do not match.")
            else:
                try:
                    success, message = reset_password(
                        email,
                        new_password
                    )

                    if success:
                        st.success(message)
                        st.session_state.reset_email = None
                        st.session_state.reset_otp_sent = False
                        st.session_state.reset_otp_verified = False
                        st.session_state.page = "Login"
                        st.rerun()
                    else:
                        st.error(message)

                except Exception as error:
                    st.error(f"Password reset error: {error}")

    if st.button("Back to Login"):
        st.session_state.reset_email = None
        st.session_state.reset_otp_sent = False
        st.session_state.reset_otp_verified = False
        st.session_state.page = "Login"
        st.rerun()


def show_sidebar():

    user = st.session_state.user
    role = st.session_state.role

    if not user:
        return

    user_id = user.get("id")
    username = user.get("username", "User")

    # ==============================================
    # SIDEBAR
    # ==============================================

    with st.sidebar:

        st.markdown("## 🤖 Enterprise IT Assistant")

        st.divider()

        st.write(f"Welcome, **{username}**")

        st.caption(f"Role: {role.title()}")

        st.divider()

        if role == "admin":

            menu_items = [
                "Dashboard",
                "AI Chat",
                "Employee Management",
                "Company Documents",
                "Upload Company PDF",
                "Archived Employees"
            ]

        else:

            menu_items = [
                "Dashboard",
                "AI Chat",
                "Upload Personal PDF",
                "My Personal PDFs"
            ]

        for item in menu_items:

            if st.button(
                item,
                key=f"menu_{item}",
                use_container_width=True
            ):

                st.session_state.page = item
                st.rerun()

        st.divider()

        if role in ["admin", "employee"]:

            st.markdown("### Chat History")

            if st.button(
                "📚 View All Chats",
                key="view_all_chat_history",
                use_container_width=True
            ):
                st.session_state.page = "Chat History"
                st.rerun()

            if st.button(
                "➕ New Chat",
                use_container_width=True
            ):

                conversation_id = create_conversation(
                    user_id,
                    "New Chat"
                )

                st.session_state.selected_conversation = conversation_id
                st.session_state.page = "AI Chat"

                st.rerun()

            try:

                conversations = get_conversations(user_id)

                for conversation_id, title, created_at in conversations:

                    if st.button(
                        title,
                        key=f"history_{conversation_id}",
                        use_container_width=True
                    ):

                        st.session_state.selected_conversation = conversation_id
                        st.session_state.page = "AI Chat"

                        st.rerun()

            except Exception as error:

                st.error(f"Chat history error: {error}")

        st.divider()

        if st.button(
            "🚪 Logout",
            use_container_width=True
        ):

            logout_user()


# ==================================================
# MAIN DASHBOARD
# ==================================================

def show_dashboard():

    user = st.session_state.user
    role = st.session_state.role

    if not user:
        logout_user()
        return

    user_id = user.get("id")
    username = user.get("username", "User")

    # ==============================================
    # DASHBOARD HEADER
    # ==============================================


    st.markdown(f"### Welcome back, {username}!")

    st.write(
        "Welcome to your Enterprise IT Knowledge Assistant."
    )

    # ==============================================
    # DASHBOARD NAVIGATION
    # ==============================================

    if role == "admin":

        st.info(
            "You are logged in as Administrator. "
            "Manage employees and company documents."
        )

        col1, col2 = st.columns(2)

        with col1:

            if st.button(
                "Manage Employees",
                use_container_width=True
            ):

                st.session_state.page = "Employee Management"
                st.rerun()

            if st.button(
                "View Company Documents",
                use_container_width=True
            ):

                st.session_state.page = "Company Documents"
                st.rerun()

        with col2:

            if st.button(
                "Upload Company PDF",
                use_container_width=True
            ):

                st.session_state.page = "Upload Company PDF"
                st.rerun()

            if st.button(
                "Archived Employees",
                use_container_width=True
            ):

                st.session_state.page = "Archived Employees"
                st.rerun()

    elif role == "employee":

        st.info(
            "You can chat with company knowledge and "
            "your own uploaded personal documents."
        )

        col1, col2 = st.columns(2)

        with col1:

            if st.button(
                "Open AI Chat",
                use_container_width=True
            ):

                st.session_state.page = "AI Chat"
                st.rerun()

        with col2:

            if st.button(
                "Upload Personal PDF",
                use_container_width=True
            ):

                st.session_state.page = "Upload Personal PDF"
                st.rerun()

# ==================================================
# EMPLOYEE MANAGEMENT
# ==================================================

def show_employee_management():

    st.title("👥 Employee Management")
    st.write("Manage employee registrations and account status.")

    admin_id = st.session_state.user["id"]

    pending_tab, active_tab, remove_tab = st.tabs([
        "⏳ Pending Approvals",
        "👨‍💼 Active Employees",
        "🗑️ Remove Employee"
    ])

    # --------------------------------------------------
    # PENDING EMPLOYEES
    # --------------------------------------------------

    with pending_tab:

        st.subheader("Pending Employee Requests")

        try:
            pending_users = get_pending_users(admin_id)
        except Exception as error:
            pending_users = []
            st.error(f"Unable to load pending employees: {error}")

        if not pending_users:
            st.info("No pending employee requests.")
        else:
            for employee in pending_users:

                employee_id = employee["id"]
                username = employee["username"]
                email = employee["email"]

                with st.container(border=True):

                    st.write(f"**Name:** {username}")
                    st.write(f"**Email:** {email}")
                    st.write("**Status:** PENDING")

                    col1, col2 = st.columns(2)

                    with col1:
                        if st.button(
                            "✅ Approve",
                            key=f"approve_{employee_id}",
                            use_container_width=True
                        ):
                            success, message = approve_employee(
                                admin_id,
                                employee_id
                            )

                            if success:
                                st.success(message)
                                st.rerun()
                            else:
                                st.error(message)

                    with col2:
                        if st.button(
                            "❌ Reject",
                            key=f"reject_{employee_id}",
                            use_container_width=True
                        ):
                            success, message = reject_employee(
                                admin_id,
                                employee_id
                            )

                            if success:
                                st.success(message)
                                st.rerun()
                            else:
                                st.error(message)

    # --------------------------------------------------
    # ACTIVE EMPLOYEES
    # --------------------------------------------------

    with active_tab:

        st.subheader("Employee Accounts")

        try:
            employees = get_all_employees(admin_id)
        except Exception as error:
            employees = []
            st.error(f"Unable to load employees: {error}")

        if not employees:
            st.info("No employee accounts found.")
        else:
            for employee in employees:

                employee_id = employee["id"]
                username = employee["username"]
                email = employee["email"]
                status = employee.get("status", "ACTIVE")

                with st.container(border=True):

                    st.write(f"**Name:** {username}")
                    st.write(f"**Email:** {email}")
                    st.write(f"**Status:** {status}")

                    if status == "ACTIVE":

                        if st.button(
                            "🚫 Block Employee",
                            key=f"block_{employee_id}",
                            use_container_width=True
                        ):
                            success, message = block_employee(
                                admin_id,
                                employee_id
                            )

                            if success:
                                st.success(message)
                                st.rerun()
                            else:
                                st.error(message)

                    elif status == "BLOCKED":

                        if st.button(
                            "🔓 Unblock Employee",
                            key=f"unblock_{employee_id}",
                            use_container_width=True
                        ):
                            success, message = unblock_employee(
                                admin_id,
                                employee_id
                            )

                            if success:
                                st.success(message)
                                st.rerun()
                            else:
                                st.error(message)


    # --------------------------------------------------
    # REMOVE EMPLOYEE
    # --------------------------------------------------

    with remove_tab:

        st.subheader("Remove Employee Account")
        st.warning(
            "Removing an employee archives the account. "
            "Personal PDFs and chat history remain retained by default."
        )

        try:
            removable_employees = get_all_employees(admin_id)
        except Exception as error:
            removable_employees = []
            st.error(f"Unable to load employees: {error}")

        if not removable_employees:
            st.info("No employee accounts available.")
        else:
            for employee in removable_employees:

                employee_id = employee["id"]
                username = employee["username"]
                email = employee["email"]
                status = employee.get("status", "UNKNOWN")

                with st.container(border=True):
                    st.write(f"**Name:** {username}")
                    st.write(f"**Email:** {email}")
                    st.write(f"**Status:** {status}")

                    confirmed = st.checkbox(
                        "I confirm that I want to remove this employee.",
                        key=f"confirm_remove_employee_{employee_id}"
                    )

                    if st.button(
                        "Remove Employee",
                        key=f"remove_employee_{employee_id}",
                        disabled=not confirmed,
                        use_container_width=True
                    ):
                        success, message = remove_employee(
                            admin_id,
                            employee_id
                        )

                        if success:
                            st.success(message)
                            st.rerun()
                        else:
                            st.error(message)

# ==================================================
# ARCHIVED EMPLOYEES
# ==================================================

def show_archived_employees():

    st.title("🗂️ Archived Employees")

    st.info(
        "Removed employee accounts are stored here. "
        "Their personal documents and chat history are retained "
        "until an administrator permanently deletes them."
    )

    admin_id = st.session_state.user["id"]

    try:
        archived_users = get_archived_employees(admin_id)
    except Exception as error:
        st.error(f"Unable to load archived employees: {error}")
        return

    if not archived_users:
        st.success("No archived employees found.")
        return

    for employee in archived_users:

        old_user_id = employee["old_user_id"]
        username = employee["username"]
        email = employee["email"]
        removed_at = employee["removed_at"]
        archive_status = employee["archive_status"]

        with st.container(border=True):

            st.subheader(username)
            st.write(f"**Email:** {email}")
            st.write(f"**Removed At:** {removed_at}")
            st.write(f"**Archive Status:** {archive_status}")

            if archive_status == "RETAINED":

                st.warning(
                    "Personal PDFs and chat history are retained."
                )

                confirm_key = f"confirm_permanent_{old_user_id}"

                confirmed = st.checkbox(
                    "I understand this action permanently deletes "
                    "the employee's archived data.",
                    key=confirm_key
                )

                if st.button(
                    "🗑️ Permanently Delete Data",
                    key=f"permanent_delete_{old_user_id}",
                    disabled=not confirmed,
                    use_container_width=True
                ):

                    try:
                        # Delete chat rows first. The chat-history function
                        # explicitly removes child messages before conversations.
                        chats_deleted = permanently_delete_archived_employee_chats(
                            admin_id,
                            old_user_id
                        )

                        if (
                            not isinstance(chats_deleted, tuple)
                            or len(chats_deleted) < 2
                            or chats_deleted[0] is not True
                        ):
                            chat_message = (
                                chats_deleted[1]
                                if isinstance(chats_deleted, tuple)
                                and len(chats_deleted) > 1
                                else "Chat history deletion did not complete."
                            )
                            st.error(
                                f"Could not delete archived chat history: {chat_message}"
                            )
                            return

                        # Only delete personal vectors after chat deletion succeeds.
                        documents_deleted = permanently_delete_archived_personal_data(
                            admin_id,
                            old_user_id
                        )

                        if (
                            not isinstance(documents_deleted, tuple)
                            or len(documents_deleted) < 2
                            or documents_deleted[0] is not True
                        ):
                            document_message = (
                                documents_deleted[1]
                                if isinstance(documents_deleted, tuple)
                                and len(documents_deleted) > 1
                                else "Personal PDF deletion did not complete."
                            )
                            st.error(
                                "Chat history was deleted, but personal PDF data "
                                f"could not be deleted: {document_message}. "
                                "The archive remains marked RETAINED."
                            )
                            return

                        success, message = mark_archive_permanently_deleted(
                            admin_id,
                            old_user_id
                        )

                        if success:
                            st.success(
                                "Archived employee data permanently deleted."
                            )
                            st.rerun()
                        else:
                            st.error(
                                "Chat history and personal PDF data were deleted, "
                                f"but the archive status could not be updated: {message}"
                            )

                    except Exception as error:
                        st.error(
                            f"Permanent deletion failed: {error}"
                        )

            else:
                st.success("This employee's archived data is deleted.")

# ==================================================
# COMPANY DOCUMENTS
# ==================================================

def show_company_documents():

    st.title("📚 Company Documents")

    st.write(
        "View and manage documents uploaded by the administrator."
    )

    user = st.session_state.user

    try:
        documents = list_company_pdfs(user)
    except Exception as error:
        st.error(f"Unable to load company documents: {error}")
        return

    if not documents:
        st.info("No company documents uploaded yet.")
        return

    st.metric("Total Company PDFs", len(documents))

    for document in documents:

        document_id = document["id"]
        filename = document["filename"]
        pages = document.get("pages", 0)
        chunks = document.get("chunks", 0)
        uploaded_at = document.get("uploaded_at", "N/A")

        with st.container(border=True):

            col1, col2 = st.columns([3, 1])

            with col1:
                st.subheader(f"📄 {filename}")
                st.caption(f"Uploaded: {uploaded_at}")

            with col2:
                st.write(f"Pages: {pages}")
                st.write(f"Chunks: {chunks}")

            confirm = st.checkbox(
                "Confirm document deletion",
                key=f"confirm_company_delete_{document_id}"
            )

            if st.button(
                "🗑️ Delete Document",
                key=f"delete_company_{document_id}",
                disabled=not confirm,
                use_container_width=True
            ):

                success, message = delete_company_pdf(
                    document_id,
                    user
                )

                if success:
                    st.success(message)
                    st.rerun()
                else:
                    st.error(message)


# ==================================================
# UPLOAD COMPANY PDF
# ==================================================

def show_upload_company_pdf():

    st.title("📤 Upload Company PDF")

    st.info(
        "Upload company policy documents and IT knowledge PDFs. "
        "Employees can access these documents through AI Chat."
    )

    uploaded_file = st.file_uploader(
        "Choose a PDF file",
        type=["pdf"],
        key="company_pdf_uploader"
    )

    if uploaded_file is not None:

        st.write(f"**Selected file:** {uploaded_file.name}")
        st.write(
            f"**File size:** {uploaded_file.size / 1024:.2f} KB"
        )

        if st.button(
            "Upload and Process PDF",
            use_container_width=True
        ):

            with st.spinner("Processing company PDF..."):

                try:
                    result = upload_pdf(
                        uploaded_file,
                        st.session_state.user
                    )

                    if isinstance(result, dict):
                        st.success("Company PDF uploaded successfully!")

                        st.write(f"**Filename:** {result.get('filename')}")
                        st.write(f"**Pages:** {result.get('pages')}")
                        st.write(f"**Chunks:** {result.get('chunks')}")
                        st.write(f"**Vectors:** {result.get('vectors')}")

                    else:
                        st.error(str(result))

                except Exception as error:
                    st.error(f"PDF upload failed: {error}")
# ==================================================
# MY PERSONAL PDFs
# ==================================================

def show_personal_pdfs():

    st.title("📁 My Personal PDFs")

    st.info(
        "These documents are private and accessible only "
        "through your employee account."
    )

    user = st.session_state.user

    try:
        documents = list_personal_pdfs(user)
    except Exception as error:
        st.error(f"Unable to load personal PDFs: {error}")
        return

    if not documents:
        st.info("You have not uploaded any personal PDFs yet.")
        return

    st.metric("My Personal PDFs", len(documents))

    for document in documents:

        filename = document["filename"]
        pages = document.get("pages", 0)
        chunks = document.get("chunks", 0)

        with st.container(border=True):

            col1, col2 = st.columns([3, 1])

            with col1:
                st.subheader(f"📄 {filename}")

            with col2:
                st.write(f"Pages: {pages}")
                st.write(f"Chunks: {chunks}")

            confirm = st.checkbox(
                "Confirm deletion",
                key=f"confirm_personal_delete_{filename}"
            )

            if st.button(
                "🗑️ Delete PDF",
                key=f"delete_personal_{filename}",
                disabled=not confirm,
                use_container_width=True
            ):

                success, message = delete_personal_pdf(
                    user,
                    filename
                )

                if success:
                    st.success(message)
                    st.rerun()
                else:
                    st.error(message)


# ==================================================
# UPLOAD PERSONAL PDF
# ==================================================

def show_upload_personal_pdf():

    st.title("📤 Upload Personal PDF")

    st.info(
        "Upload your own PDF documents. "
        "Only you can access these documents."
    )

    uploaded_file = st.file_uploader(
        "Choose a PDF file",
        type=["pdf"],
        key="personal_pdf_uploader"
    )

    if uploaded_file is not None:

        st.write(f"**Selected file:** {uploaded_file.name}")
        st.write(
            f"**File size:** {uploaded_file.size / 1024:.2f} KB"
        )

        if st.button(
            "Upload Personal PDF",
            use_container_width=True
        ):

            with st.spinner("Uploading and processing your PDF..."):

                try:
                    result = upload_personal_pdf(
                        uploaded_file,
                        st.session_state.user
                    )

                    if isinstance(result, dict):
                        st.success("Personal PDF uploaded successfully!")

                        st.write(f"**Filename:** {result.get('filename')}")
                        st.write(f"**Pages:** {result.get('pages')}")
                        st.write(f"**Chunks:** {result.get('chunks')}")
                        st.write(f"**Vectors:** {result.get('vectors')}")

                    else:
                        st.error(str(result))

                except Exception as error:
                    st.error(f"Personal PDF upload failed: {error}")


# ==================================================
# ADMIN EMPLOYEE LOOKUP THROUGH AI CHAT
# ==================================================

def answer_admin_employee_question(question, admin_id, previous_question=None):
    """Answer employee-directory questions from SQLite for admins only.

    This deliberately uses parameterized SQL and returns only non-secret
    employee fields. Passwords, OTPs, and authentication data are never read.
    Return None when the question is not an employee-record question.
    """

    if str(st.session_state.get("role", "")).lower() != "admin":
        return None

    q = str(question or "").strip().lower()
    previous_q = str(previous_question or "").strip().lower()

    # Resolve short follow-ups such as "list them", "show me", or "names?"
    # using the immediately preceding employee-directory question.
    follow_up_phrases = (
        "list them", "show them", "show me", "list these", "their names",
        "names?", "list all", "show all", "give me the list", "and their details"
    )
    previous_is_employee_query = any(
        term in previous_q for term in (
            "employee", "employees", "staff", "team member", "team members"
        )
    )
    if previous_is_employee_query and any(phrase in q for phrase in follow_up_phrases):
        previous_status = next(
            (status_word for status_word in ("pending", "blocked", "active", "rejected", "archived")
             if status_word in previous_q),
            None
        )
        if previous_status == "archived":
            q = "list archived employees"
        elif previous_status:
            q = f"list {previous_status} employees"
        else:
            q = "list employees"

    employee_terms = (
        "employee", "employees", "staff", "team member", "team members",
        "pending", "blocked", "active employee", "registered employee",
        "archived employee", "archived employees"
    )
    if not any(term in q for term in employee_terms):
        return None

    connection = None
    try:
        connection = sqlite3.connect(USERS_DB)
        connection.row_factory = sqlite3.Row
        cursor = connection.cursor()

        # Verify the caller is still an active administrator.
        cursor.execute(
            "SELECT role, status FROM users WHERE id = ?",
            (admin_id,)
        )
        admin_row = cursor.fetchone()
        if (
            not admin_row
            or str(admin_row["role"]).lower() != "admin"
            or str(admin_row["status"]).upper() != "ACTIVE"
        ):
            return "I could not verify active administrator access. Please log in again."

        if "archived" in q:
            cursor.execute(
                """SELECT username, email, removed_at, archive_status
                   FROM archived_employees
                   ORDER BY removed_at DESC LIMIT 100"""
            )
            rows = cursor.fetchall()
            if not rows:
                return "There are no archived employee records."
            lines = ["### Archived employee records", ""]
            for row in rows:
                lines.append(
                    f"- **{row['username']}** | {row['email']} | "
                    f"Removed: {row['removed_at']} | Archive status: {row['archive_status']}"
                )
            return "\n".join(lines)

        status = None
        if "pending" in q:
            status = "PENDING"
        elif "blocked" in q:
            status = "BLOCKED"
        elif "active" in q:
            status = "ACTIVE"
        elif "rejected" in q:
            status = "REJECTED"

        base_sql = (
            "SELECT id, username, email, status, created_at "
            "FROM users WHERE LOWER(role) = 'employee'"
        )
        params = []
        if status:
            base_sql += " AND UPPER(status) = ?"
            params.append(status)

        # If an email address is included, return that employee's record.
        import re
        email_match = re.search(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", question)
        if email_match:
            base_sql += " AND LOWER(email) = LOWER(?)"
            params.append(email_match.group(0))
            cursor.execute(base_sql + " ORDER BY id DESC LIMIT 20", params)
            rows = cursor.fetchall()
            if not rows:
                return f"No employee record found for **{email_match.group(0)}**."
            lines = ["### Employee details", ""]
            for row in rows:
                lines.extend([
                    f"- **Employee ID:** {row['id']}",
                    f"- **Name:** {row['username']}",
                    f"- **Email:** {row['email']}",
                    f"- **Status:** {row['status']}",
                    f"- **Registered:** {row['created_at']}",
                    ""
                ])
            return "\n".join(lines)

        # For name searches, remove common request words and search remaining
        # meaningful words against the employee's name/email.
        stop_words = {
            "show", "find", "search", "get", "tell", "me", "details", "detail",
            "of", "for", "the", "all", "list", "employee", "employees", "staff",
            "member", "members", "who", "is", "are", "please", "give", "about",
            "name", "email", "id", "status", "registered", "recently", "registered"
        }
        words = [w for w in re.findall(r"[a-zA-Z0-9_]+", q) if w not in stop_words]
        if status:
            words = [w for w in words if w not in {status.lower(), "employees"}]

        # Status/count requests and broad employee-list requests.
        if any(term in q for term in ("how many", "count", "total", "number of")):
            count_sql = "SELECT COUNT(*) FROM users WHERE LOWER(role) = 'employee'"
            count_params = []
            if status:
                count_sql += " AND UPPER(status) = ?"
                count_params.append(status)
            cursor.execute(count_sql, count_params)
            count = cursor.fetchone()[0]
            label = status.lower() if status else "total"
            return f"There are **{count} {label} employee(s)**."

        # If there are useful search terms, use them to find names or emails.
        if words and not (len(words) == 1 and words[0] in {"employee", "employees"}):
            for word in words:
                base_sql += " AND (LOWER(username) LIKE ? OR LOWER(email) LIKE ?)"
                params.extend([f"%{word}%", f"%{word}%"])

        base_sql += " ORDER BY id DESC LIMIT 100"
        cursor.execute(base_sql, params)
        rows = cursor.fetchall()
        if not rows:
            label = f" with status {status}" if status else " matching your search"
            return "No employee records found" + label + "."

        title = f"{status.title()} employees" if status else "Employee records"
        lines = [f"### {title} ({len(rows)} shown)", ""]
        for row in rows:
            lines.append(
                f"- **{row['username']}** | ID: {row['id']} | "
                f"Email: {row['email']} | Status: {row['status']} | "
                f"Registered: {row['created_at']}"
            )
        if len(rows) == 100:
            lines.extend(["", "Showing the latest 100 records."])
        return "\n".join(lines)

    except sqlite3.Error as error:
        return f"I could not retrieve employee records from the database: {error}"
    finally:
        if connection is not None:
            connection.close()


# ==================================================
# AI CHAT
# ==================================================

def display_sources(sources):
    """Render source labels with readable, safely escaped text."""
    if not sources:
        return

    with st.expander("View Sources"):
        source_items = (
            list(sources)
            if isinstance(sources, (list, tuple))
            else [sources]
        )

        for source_item in source_items:
            safe_source = html.escape(str(source_item))
            st.markdown(
                f"<div style='color:#102A5C; background-color:#FFFFFF; "
                f"padding:5px 8px; margin:3px 0;'>• {safe_source}</div>",
                unsafe_allow_html=True
            )


def show_ai_chat():

    st.title("🤖 Enterprise IT Knowledge Assistant")

    user = st.session_state.user
    user_id = user["id"]

    # Create a conversation if one is not selected
    conversation_id = st.session_state.selected_conversation

    if conversation_id is None:
        conversation_id = create_conversation(
            user_id,
            "New Chat"
        )
        st.session_state.selected_conversation = conversation_id

    if st.session_state.role == "admin":
        st.caption(
            "Ask about company documents and employee records (for admins only)."
        )
    else:
        st.caption(
            "Ask questions about company documents and your personal PDF documents."
        )

    # Display previous messages
    try:
        messages = get_messages(conversation_id, user_id)
    except Exception as error:
        st.error(f"Unable to load chat history: {error}")
        messages = []

    for message in messages:

        role = message.get("role", "assistant")
        content = message.get("content", "")

        display_role = (
            "assistant"
            if role.lower() in ["assistant", "ai"]
            else "user"
        )

        with st.chat_message(display_role):
            st.markdown(content)
            display_sources(message.get("sources"))

    # Chat input
    question = st.chat_input(
        "Ask your question here..."
    )

    if question:

        # Render the submitted question immediately in this run.
        with st.chat_message("user"):
            st.markdown(question)

        # Save user question to persistent chat history.
        save_message(
            conversation_id,
            user_id,
            "user",
            question
        )

        answer = "Sorry, an answer could not be generated."
        sources = []

        with st.spinner("Searching documents and generating answer..."):

            try:
                # Admin employee-directory questions are answered directly
                # from users.db. Other questions continue through the RAG flow.
                admin_employee_answer = None
                if st.session_state.role == "admin":
                    previous_user_question = None
                    for prior_message in reversed(messages):
                        if str(prior_message.get("role", "")).lower() in ("user", "human"):
                            previous_user_question = prior_message.get("content", "")
                            break

                    admin_employee_answer = answer_admin_employee_question(
                        question,
                        user_id,
                        previous_question=previous_user_question
                    )

                if admin_employee_answer is not None:
                    answer = admin_employee_answer
                    sources = ["Employee records database (users.db)"]
                else:
                    recent_chat_history = [
                        f"{item.get('role', 'user')}: {item.get('content', '')}"
                        for item in messages[-6:]
                    ]

                    response = generate_answer(
                        question,
                        user_id=user_id,
                        chat_history=recent_chat_history
                    )

                    if isinstance(response, dict):
                        answer = response.get(
                            "answer",
                            "Unable to generate an answer."
                        )
                        sources = response.get("sources", [])
                    else:
                        answer = str(response)
                        sources = []

                # Save assistant response
                save_message(
                    conversation_id,
                    user_id,
                    "assistant",
                    answer,
                    sources
                )

            except Exception as error:

                answer = (
                    "Sorry, an error occurred while "
                    "generating the answer."
                )

                save_message(
                    conversation_id,
                    user_id,
                    "assistant",
                    answer
                )

                st.error(f"AI Chat Error: {error}")

        # Render the answer immediately instead of relying on a rerun to
        # reload the just-saved message from SQLite.
        with st.chat_message("assistant"):
            st.markdown(answer)
            display_sources(sources)


# ==================================================
# CHAT HISTORY
# ==================================================

def show_chat_history():

    st.title("💬 Chat History")

    user_id = get_current_user_id()

    try:
        conversations = get_conversations(user_id)
    except Exception as error:
        st.error(f"Unable to load chat history: {error}")
        return

    if not conversations:
        st.info("No previous conversations found.")
        return

    for conversation_id, title, created_at in conversations:

        with st.container(border=True):

            st.write(f"**{title}**")
            st.caption(f"Created: {created_at}")

            col1, col2 = st.columns(2)

            with col1:

                if st.button(
                    "Open Chat",
                    key=f"open_history_{conversation_id}",
                    use_container_width=True
                ):

                    st.session_state.selected_conversation = (
                        conversation_id
                    )

                    st.session_state.page = "AI Chat"
                    st.rerun()

            with col2:

                if st.button(
                    "Delete Chat",
                    key=f"delete_history_{conversation_id}",
                    use_container_width=True
                ):

                    success, message = delete_conversation(
                        conversation_id,
                        user_id
                    )

                    if success:
                        if (
                            st.session_state.selected_conversation
                            == conversation_id
                        ):
                            st.session_state.selected_conversation = None

                        st.success(message)
                        st.rerun()
                    else:
                        st.error(message)


# ==================================================
# MAIN PAGE ROUTING
# ==================================================

def run_application():

    # Check whether user is logged in
    if st.session_state.logged_in:

        if not validate_active_session():
            st.warning(
                "Your account is no longer active. Please login again."
            )
            st.session_state.logged_in = False
            st.session_state.user = None
            st.session_state.role = None
            st.session_state.page = "Home"
            st.rerun()
            return

        # Show application header and persistent sidebar on every logged-in page
        show_header()
        show_sidebar()

        page = st.session_state.page
        role = st.session_state.role

        if page == "Dashboard":
            show_dashboard()

        elif page == "Employee Management" and role == "admin":
            show_employee_management()

        elif page == "Archived Employees" and role == "admin":
            show_archived_employees()

        elif page == "Company Documents" and role == "admin":
            show_company_documents()

        elif page == "Upload Company PDF" and role == "admin":
            show_upload_company_pdf()

        elif page == "AI Chat" and role in ["admin", "employee"]:
            show_ai_chat()

        elif page == "Chat History" and role in ["admin", "employee"]:
            show_chat_history()

        elif page == "Upload Personal PDF" and role == "employee":
            show_upload_personal_pdf()

        elif page == "My Personal PDFs" and role == "employee":
            show_personal_pdfs()

        else:
            st.session_state.page = "Dashboard"
            st.rerun()

    else:

        page = st.session_state.page

        if page == "Home":
            show_home_page()

        elif page == "Login":
            show_login_page()

        elif page == "OTP Verification":
            show_otp_verification_page()

        elif page == "Register":
            show_register_page()

        elif page == "Forgot Password":
            show_forgot_password_page()

        elif page == "Reset Password":
            show_reset_password_page()

        else:
            st.session_state.page = "Home"
            st.rerun()


# ==================================================
# APPLICATION ENTRY POINT
# ==================================================

if __name__ == "__main__":

    try:
        run_application()

    except Exception as error:

        st.error("Application encountered an unexpected error.")

        with st.expander("View Error Details"):
            st.exception(error)

    st.markdown(
        """
        <div class="app-footer" style="
            text-align:center;
            padding:20px;
            color:#526581;
            font-size:13px;
        ">
            Enterprise IT Knowledge Assistant
            <br>
            RAG-Based Generative AI Application
        </div>
        """,
        unsafe_allow_html=True
    )
