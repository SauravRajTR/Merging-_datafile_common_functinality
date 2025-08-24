from openpyxl import load_workbook
import csv

excel_path = "Merged_Test_Client_Data_with_TR_Categories.xlsx"
csv_path = "output_Merged_Test_Client_Data_with_TR_Categories.csv"
sheet_name = None  # None for active sheet, or set to a sheet name

wb = load_workbook(excel_path, data_only=True, read_only=True)
ws = wb[sheet_name] if sheet_name else wb.active

with open(csv_path, "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    for row in ws.iter_rows(values_only=True):
        writer.writerow([] if row is None else ["" if v is None else v for v in row])       
        
        