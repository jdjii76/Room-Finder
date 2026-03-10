# 🏫 Classroom Availability Finder

This Streamlit web application helps college departments find open classrooms within specific buildings by cross-referencing a **Master Room List** with a **Course Schedule**. 

It accounts for class times, days of the week, and required room capacity, while automatically including a custom buffer (default 15 minutes) between classes.

## 🚀 How to Use
1. **Upload Files:** Drag and drop your `Master Room List` (Excel/CSV) and your `Current Schedule` (Excel/CSV).
2. **Set Requirements:**
    * Select the **Days** (e.g., Tuesday/Thursday).
    * Pick your **Start** and **End** times (5-minute increments).
    * Define the **Minimum Capacity** needed.
3. **Search:** Click "Search for Rooms" to see a real-time list of available spaces.
4. **Debug:** Use the "Show Busy Rooms" expander to see which rooms were excluded and why.

## 🔒 Data Privacy
* **Temporary Processing:** Files uploaded to this app are processed in volatile memory (RAM) only. 
* **No Permanent Storage:** No data is saved to a database, hard drive, or GitHub. 
* **Session Based:** Once the browser tab is closed, all uploaded data is cleared.

## 🛠️ Local Installation
If you want to run this locally:
1. Clone the repository.
2. Create a virtual environment: `python -m venv .venv`
3. Activate the environment: 
   - Windows: `.\.venv\Scripts\Activate.ps1`
4. Install dependencies: `pip install -r requirements.txt`
5. Run the app: `streamlit run app.py`

## 📊 Requirements
* Python 3.9+
* Streamlit
* Pandas
* Openpyxl (for Excel support)