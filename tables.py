import pdfplumber
import pandas as pd
import re

# Array to store tables as DataFrames
tables_array = []

# Function to extract only value inside parentheses, if present
def clean_cell(cell):
    if cell is None:
        return None
    cell = str(cell).replace("\n", " ")  # Normalize newlines
    match = re.search(r'\(([\d.]+)\)', cell)
    return match.group(1) if match else cell.strip()

def get_all_table_headers():
    headers_list = []
    for i, df in enumerate(tables_array):
        headers_list.append(df.columns.tolist())
    return headers_list

# Function to extract tables and access specific cell
def getTable(tab_index, row, col):
    tables_array.clear()  # Clear global list before reloading

    with pdfplumber.open("2024ENGG_CAP1_CutOff_removed.pdf") as pdf:
        for page in pdf.pages:
            tables = page.extract_tables()
            for table in tables:
                if table:  # Skip empty tables
                    # Clean each cell in the table
                    cleaned_table = [
                        [clean_cell(cell) for cell in row]
                        for row in table
                    ]
                    df = pd.DataFrame(cleaned_table[1:], columns=cleaned_table[0])  # First row = headers
                    tables_array.append(df)

    # ✅ Access and print the requested cell
    print(tables_array[tab_index])
    print(tables_array[tab_index].iloc[row, col])

getTable(0, 0, 0)