#streamlit run app.py
import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import re


# --- HELPER FUNCTIONS ---
def parse_time(time_str):
    """Converts '9:10AM' to a comparable time object."""
    try:
        t_str = str(time_str).strip().upper().replace(" ", "")
        return datetime.strptime(t_str, '%I:%M%p').time()
    except:
        return None


def time_to_dt(t):
    return datetime.combine(datetime.today(), t)


def is_overlapping(req_start, req_end, class_start, class_end, buffer_mins=15):
    """
    Returns True if a class conflicts with your requested time.
    Applies the buffer to the EXISTING scheduled class.
    """
    b = timedelta(minutes=buffer_mins)
    # Convert all to datetime for math
    rs, re_ = time_to_dt(req_start), time_to_dt(req_end)
    cs, ce = time_to_dt(class_start), time_to_dt(class_end)

    # Logic: A conflict exists if the class doesn't end before you start
    # AND doesn't start after you end.
    return not (ce + b <= rs or cs >= re_ + b)


def clean_room_id(text):
    """Standardizes 'Prillaman Health Sci- 1105' and 'HS 1105' to just '1105'."""
    text = str(text).upper()
    # Extract just the digits and any trailing letters (like 1001A)
    match = re.search(r'(\d+[A-Z]?)', text)
    return match.group(1) if match else text


# --- APP LAYOUT ---
st.set_page_config(page_title="Room Finder Fix", layout="wide")
st.title("🏫 Classroom Availability Finder")

col1, col2 = st.columns(2)
with col1:
    master_file = st.file_uploader("Upload Master Room List", type=["csv", "xlsx"])
with col2:
    schedule_file = st.file_uploader("Upload Class Schedule", type=["csv", "xlsx"])

if master_file and schedule_file:
    try:
        # Load Master
        m_df = pd.read_excel(master_file) if master_file.name.endswith('.xlsx') else pd.read_csv(master_file)
        master_df = m_df.iloc[:, [1, 2, 6]].copy()
        master_df.columns = ['RoomID', 'RoomName', 'Capacity']
        master_df['CleanID'] = master_df['RoomID'].apply(clean_room_id)

        # Load Schedule
        s_raw = pd.read_excel(schedule_file) if schedule_file.name.endswith('.xlsx') else pd.read_csv(schedule_file)
        header_row = 0
        for i, row in s_raw.iterrows():
            if 'Course Num/Sec' in row.values:
                header_row = i + 1
                break

        schedule_file.seek(0)
        sched_df = pd.read_excel(schedule_file, skiprows=header_row) if schedule_file.name.endswith(
            '.xlsx') else pd.read_csv(schedule_file, skiprows=header_row)

        # --- FILTERS ---
        st.sidebar.header("Search Parameters")
        target_days = st.sidebar.multiselect("Days", ["M", "T", "W", "R", "F"], default=["T", "R"])
        start_t = st.sidebar.time_input("Start Time", value=datetime.strptime("12:45PM", "%I:%M%p").time(), step=300)
        end_t = st.sidebar.time_input("End Time", value=datetime.strptime("02:05PM", "%I:%M%p").time(), step=300)
        min_cap = st.sidebar.number_input("Min Capacity", min_value=1, value=35)
        buffer = st.sidebar.slider("Buffer (mins)", 0, 30, 15)

        if st.sidebar.button("Search for Rooms"):
            busy_rooms = []

            for _, row in sched_df.iterrows():
                if pd.isna(row.get('Times')) or pd.isna(row.get('Days')): continue

                try:
                    s_str, e_str = str(row['Times']).split('-')
                    c_start, c_end = parse_time(s_str), parse_time(e_str)
                    c_days = list(str(row['Days']).replace(" ", "").upper())

                    if any(d in target_days for d in c_days):
                        if is_overlapping(start_t, end_t, c_start, c_end, buffer):
                            busy_rooms.append(clean_room_id(row['Location']))
                except:
                    continue

            # Final Filter
            available = master_df[
                (~master_df['CleanID'].isin(busy_rooms)) &
                (master_df['Capacity'] >= min_cap)
                ].copy()

            st.subheader(f"Found {len(available)} Available Rooms")
            st.dataframe(available[['RoomID', 'RoomName', 'Capacity']], use_container_width=True)

            with st.expander("Debug: Why were other rooms hidden?"):
                st.write("The following rooms were identified as BUSY during this time:")
                st.write(list(set(busy_rooms)))

    except Exception as e:
        st.error(f"Error: {e}")