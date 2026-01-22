import pandas as pd

def inspect_headers(file_path):
    print(f"\n--- Headers for {file_path} ---")
    try:
        df = pd.read_excel(file_path, nrows=0)
        for col in df.columns:
            print(col)
    except Exception as e:
        print(f"Error reading {file_path}: {e}")

inspect_headers('customer_data.xlsx')
inspect_headers('loan_data.xlsx')
