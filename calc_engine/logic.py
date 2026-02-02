
import pandas as pd
import os
from django.conf import settings
from .models import CalculationJob

# Configuration (Hardcoded from Assumptions for now, or extracted)
VALUATION_DATE = pd.to_datetime("2024-12-31")
SALARY_INCREASE_RATE = 0.05
RETIREMENT_AGE = 60
DISCOUNT_RATE = 0.0545

def load_lookup_table():
    path = os.path.join(settings.BASE_DIR, 'calc_engine', 'lookup_table.csv')
    df = pd.read_csv(path)
    # create dict: age -> {qx, px}
    return df.set_index('age').to_dict('index')

def process_calculation(job_id):
    job = CalculationJob.objects.get(id=job_id)
    job.status = 'PROCESSING'
    job.save()

    try:
        # Load Inputs
        input_path = job.input_file.path
        if input_path.endswith('.csv'):
            # Sample CSV has 'INPUT DATA' in row 0, headers in row 2
            input_df = pd.read_csv(input_path, header=2)
        else:
            input_df = pd.read_excel(input_path, sheet_name='input_data', header=2)

        lookup_table = load_lookup_table()
        
        results = []

        for index, row in input_df.iterrows():
            emp_id = row['emp_id']
            dob = pd.to_datetime(row['date_birth'])
            current_salary = row['salary']
            
            # Calculate Age at Valuation Date
            # Simple Age: Year difference? Or exact?
            # From sample: DOB 1989-02-07, Val 2024-12-31. Age 35.
            # 2024 - 1989 = 35. Fits.
            current_age = VALUATION_DATE.year - dob.year

            # Projection Loop
            # Run until Retirement Age
            projection_year = 1
            age = current_age
            salary = current_salary

            while age <= 100: # Safety break, typically stopping rule is logic
                # Rule from sample:
                # Row 1: Age 35. Salary 11844 (This is Salary0 * 1.05).
                # Wait, sample row 1 is Age 35?
                # Sample Row 0 in "input_data" for Emp 1 is just the record.
                # Calculation sheet starts Age 35.
                # Logic: We project forward.
                
                # Increment Salary
                salary = salary * (1 + SALARY_INCREASE_RATE)
                
                # Get Rates
                rates = lookup_table.get(age)
                if not rates:
                    break # End of table
                
                qx = rates['qx']
                px = rates['px']
                
                # Calculate Outflow
                # Formula derived: Salary * qx * px
                expected_outflow = salary * qx * px
                
                results.append({
                    'emp_id': emp_id,
                    'age': age,
                    'future_salary': round(salary),
                    'survival': px * 100,
                    'death': qx * 100,
                    'expected_death_outflow': round(expected_outflow, 2)
                })
                
                if age >= RETIREMENT_AGE:
                     break
                
                age += 1
                projection_year += 1

        # Output
        output_df = pd.DataFrame(results)
        output_filename = f"output_{job_id}.csv"
        output_path = os.path.join(settings.MEDIA_ROOT, 'outputs', output_filename)
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        output_df.to_csv(output_path, index=False)
        
        job.output_file.name = f"outputs/{output_filename}"
        job.status = 'COMPLETED'
        job.log = f"Processed {len(input_df)} employees. Generated {len(output_df)} rows."
        job.save()

    except Exception as e:
        job.status = 'FAILED'
        job.log = str(e)
        job.save()
