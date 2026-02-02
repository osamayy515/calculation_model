# Django Cashflow Model (PoC)

This project is a Proof of Concept (PoC) designed to replace an existing Excel calculation model with a robust, web-based Django application. It accepts employee data via CSV/Excel, performs actuarial projections programmatically, and generates downloadable reports.

## 🚀 Key Features

* **Excel Logic Replication**: Accurately replicates actuarial calculations (Salary Projection, Mortality Outflow) without using Excel.
* **File Handling**: Supports both `.csv` and `.xlsx` inputs, creating persistent storage for execution history.
* **Audit Trail**: Maintains a complete log of all calculation jobs with status tracking (Pending, Processing, Completed).
* **Clean UI**: Simple, Bootstrap-based interface for uploading files and viewing results.

## 🛠️ Setup Instructions

### Prerequisites

* Python 3.10+
* pip

### Installation

1. **Clone the repository**:

   ```bash
   git clone <repository-url>
   cd calculation_model
   ```
2. **Create and activate a virtual environment**:

   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # Linux/Mac
   source venv/bin/activate
   ```
3. **Install Dependencies**:

   ```bash
   pip install -r requirements.txt
   ```
4. **Initialize the Database**:

   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```
5. **Run the Development Server**:

   ```bash
   python manage.py runserver
   ```

   Access the application at `http://127.0.0.1:8000/`.

## 📖 Usage Guide

1. **Prepare Input**: Ensure your input file matches the format of `sample input data` (CSV or Excel).
   * *Note: The system expects the actual header row to be Row 3 (index 2), mirroring the provided sample structure.*
2. **Upload**: Go to the Home page and select your file in the "Upload Input File" section.
3. **Process**: Click "Process". The system will run the calculation in the background (simulated synchronously for this PoC).
4. **Download**: Once the status changes to `COMPLETED`, click the "Output" button in the Execution History table to download the results.

## 📂 Project Structure

* `calc_engine/`: Main application logic.
  * `models.py`: Database definitions for `CalculationJob`.
  * `logic.py`: Core actuarial engine (Pandas-based).
  * `views.py`: Request handling and file serving.
* `media/`: Stores uploaded inputs and generated outputs.
* `db.sqlite3`: Local development database.

For a detailed look at the system architecture and data flow, see **[DESIGN.md](DESIGN.md)**.
