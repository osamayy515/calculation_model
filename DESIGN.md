# System Design & Data Flow

## 🏗️ Architecture Overview

The system follows a standard **Django MVT (Model-View-Template)** architecture, augmented with **Pandas** for high-performance data processing.

```mermaid
graph TD
    User[User] -->|Upload CSV/Excel| View[Django View]
    View -->|Save File| DB[(Database & Storage)]
    View -->|Trigger| Engine[Calculation Engine]
    Engine -->|Read Input| DB
    Engine -->|Fetch Assumptions| Lookup[Lookup Table - CSV]
    Engine -->|Run Projection| Logic[Actuarial Logic]
    Logic -->|Generate Result| Output[Output CSV]
    Output -->|Save Path| DB
    User -->|Download Result| View
```

## 🧠 Logical Flow

### 1. Data Ingestion

* The `UploadForm` handles the file upload.
* Files are stored in `media/inputs/` with a unique path.
* A `CalculationJob` record is created with status `PENDING`.

### 2. Processing Engine (`calc_engine/logic.py`)

The `process_calculation(job_id)` function is the core driver.

1. **Initialization**:

   * Fetches the `job` from the DB.
   * Loads global assumptions (e.g., Retire Age: 60, Sal Inc: 5%).
   * Loads the Mortality Table (`lookup_table.csv`) into memory for fast $O(1)$ access.
2. **Input Parsing**:

   * Detects file type (`.csv` vs `.xlsx`).
   * **Crucial**: Skips the first row (metadata) to correctly align headers (`emp_id`, `salary`, etc.).
3. **Projection Loop** (Per Employee):

   * Determines current age based on `valuation_date` vs `dob`.
   * Iterates year-by-year from `Current Age` to `Retirement Age`.
   * **Step A**: Apply Salary Increase: $S_{t+1} = S_t \times (1 + inc\_rate)$.
   * **Step B**: Lookup Probabilities ($q_x, p_x$) for the projected age.
   * **Step C**: Calculate Outflow: $Outflow = Salary \times q_x \times p_x$.
4. **Output Generation**:

   * Results are collected into a Pandas DataFrame.
   * Probabilities are converted to percentages ($p_x \times 100$) for reporting.
   * The file is saved to `media/outputs/` as a CSV.
   * The Job status is updated to `COMPLETED`.

## 💾 Data Model

### `CalculationJob`

| Field           | Type      | Purpose                                                               |
| :-------------- | :-------- | :-------------------------------------------------------------------- |
| `id`          | UUID      | Unique identifier used for file naming and URL routing.               |
| `input_file`  | FileField | Stores the raw uploaded artifact.                                     |
| `output_file` | FileField | Stores the processed artifact.                                        |
| `status`      | CharField | Tracks state (PENDING, PROCESSING, COMPLETED, FAILED).                |
| `log`         | TextField | Captures execution metrics ("Processed 50 rows") or error tracebacks. |

## 🛡️ Error Handling

* **Parsing Errors**: If the input file is malformed, the Job status is set to `FAILED`, and the specific error message (e.g., "Missing column 'emp_id'") is saved to the log.
* **Missing Data**: The loop gracefully terminates if the matching age is not found in the Lookup Table.
