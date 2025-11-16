import pandas as pd
import numpy as np

def clean_dataframe(df):
    """
    Membersihkan nama kolom dengan menghapus karakter non-alfanumerik
    dan spasi, serta mengonversi menjadi huruf kecil.
    """
    df.columns = df.columns.str.strip()
    df.columns = df.columns.str.replace(r'[^\w\s]', '', regex=True)
    df.columns = df.columns.str.replace(r'\s+', '_', regex=True)
    df.columns = df.columns.str.lower()
    return df

def standardize_country_names(name):
    """
    Fungsi sederhana untuk standardisasi nama negara.
    """
    if pd.isna(name):
        return name
    return name.strip().lower()

def merge_population_data(population_file: str, country_info_file: str, output_file: str):
    """
    Menggabungkan data populasi dengan data kode/bendera negara
    berdasarkan nama negara.
    """
    print(f"Loading population data from: {population_file}")
    try:
        # 1. Load Data
        pop_df = pd.read_csv(population_file)
        info_df = pd.read_csv(country_info_file)
    except FileNotFoundError as e:
        print(f"Error: One of the input files was not found: {e}")
        return

    # 2. Clean Column Names
    pop_df = clean_dataframe(pop_df)
    info_df = clean_dataframe(info_df)

    # 3. Standardize Country Names (sederhana saja)
    pop_df['country_key'] = pop_df['country'].apply(standardize_country_names)
    info_df['country_key'] = info_df['country'].apply(standardize_country_names)

    # 4. Execute Merge (Left Join) - pop_df sebagai acuan utama
    print("Merging dataframes...")
    merged_df = pd.merge(
        pop_df,
        info_df,
        on='country_key',
        how='left',  # Keep all from population data
        suffixes=('_population', '_info')
    )

    # 5. Clean up - hapus kolom sementara
    merged_df = merged_df.drop(columns=['country_key', 'country_info'], errors='ignore')
    merged_df = merged_df.rename(columns={'country_population': 'country'})
    
    # 6. Simple summary
    total_countries = len(merged_df)
    matched_countries = merged_df['image_url'].notna().sum()
    
    print(f"Total countries: {total_countries}")
    print(f"Countries with flag data: {matched_countries}")
    print(f"Countries without flag data: {total_countries - matched_countries}")
    print("Note: Countries without flag data will have empty fields")

    # 7. Save Output
    print(f"Saving merged data to: {output_file}")
    merged_df.to_csv(output_file, index=False)
    print("Merge complete!")

if __name__ == '__main__':
    # This block is mostly for testing the module directly
    print("This module contains the merger logic.")