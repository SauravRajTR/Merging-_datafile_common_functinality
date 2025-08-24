import pandas as pd

# --- File paths (edit as needed) ---
MASTER_FILE = "Master Data Set Library_Italy (5).xlsx"      # optional for validation
OUTPUT_MAP_FILE = "Test_Client_Output (3).xlsx"
DATA_FILE = "Test_Client_Data (4).xlsx"
OUT_FILE = "Merged_Test_Client_Data_with_TR_Categories.xlsx"

# --- Load data ---
df_data = pd.read_excel(DATA_FILE, sheet_name="Sheet1")
df_map = pd.read_excel(OUTPUT_MAP_FILE, sheet_name="Sheet1")

# Optional: master for validation/info (not required for the merge itself)
try:
    df_master = pd.read_excel(MASTER_FILE, sheet_name="Sheet1")
except Exception:
    df_master = None

# --- Normalize column names for robustness ---
def norm_cols(df):
    df = df.copy()
    df.columns = [c.strip() for c in df.columns]
    return df

df_data = norm_cols(df_data)
df_map = norm_cols(df_map)
if df_master is not None:
    df_master = norm_cols(df_master)

# --- Identify and standardize key columns ---
# Test_Client_Data key + fields
data_key_col = None
for cand in ["Account Code", "AccountCode", "Account_Code", "Account code", "Account"]:
    if cand in df_data.columns:
        data_key_col = cand
        break
if data_key_col is None:
    raise ValueError("Account Code column not found in Test_Client_Data.")

# Test_Client_Output key + TR category, condition columns
map_key_col = None
for cand in ["Client Account Code", "Account Code", "ClientAccountCode", "Client_Account_Code"]:
    if cand in df_map.columns:
        map_key_col = cand
        break
if map_key_col is None:
    raise ValueError("Client Account Code column not found in Test_Client_Output.")

tr_col = None
for cand in ["TR Category Code", "TR_Category_Code", "TR Category"]:
    if cand in df_map.columns:
        tr_col = cand
        break
if tr_col is None:
    raise ValueError("TR Category column not found in Test_Client_Output.")

cond_col = None
for cand in ["Condition of the Assignments", "Condition", "Condition_of_the_Assignments"]:
    if cand in df_map.columns:
        cond_col = cand
        break

# --- Clean key columns (strip, uppercase strings) ---
def clean_key(s):
    if pd.isna(s):
        return s
    # Keep as string for consistent matching
    return str(s).strip()

df_data["_KEY"] = df_data[data_key_col].apply(clean_key)
df_map["_KEY"] = df_map[map_key_col].apply(clean_key)

# --- Merge (left join so every data row gets best-match in mapping) ---
merged = pd.merge(
    df_data,
    df_map[["_KEY", tr_col] + ([cond_col] if cond_col else [])],
    on="_KEY",
    how="left",
    suffixes=("", "_map")
)

# --- Optional: Validate TR Category using Master (if available) ---
# This step does not change the result, only adds descriptive info if desired.
if df_master is not None and "TR Category Code" in df_master.columns and "TR Category Description" in df_master.columns:
    df_master["_TR"] = df_master["TR Category Code"].astype(str).str.strip()
    merged["_TR"] = merged[tr_col].astype(str).str.strip()
    tr_lookup = df_master.drop_duplicates(subset=["_TR"])[["_TR", "TR Category Description"]]
    merged = merged.merge(tr_lookup, on="_TR", how="left")
    # Clean up helper
    merged = merged.drop(columns=["_TR"])

# --- Final tidy up ---
# Rename TR for clarity in output
merged = merged.rename(columns={tr_col: "TR Category Code Mapped"})
if cond_col and cond_col in merged.columns:
    merged = merged.rename(columns={cond_col: "Mapping Condition"})

# Drop helper key
merged = merged.drop(columns=["_KEY"])

# --- Write result ---
merged.to_excel(OUT_FILE, index=False)

print(f"Done. Merged file written to: {OUT_FILE}")