import sys
from pathlib import Path

# --- TEMPORARY PATH ADJUSTMENT FOR STANDALONE EXECUTION ---
# Menggunakan .resolve() untuk mendapatkan jalur absolut dan kanonik dari skrip.
script_path = Path(__file__).resolve()

# scripts_root adalah folder 'scripts' (2 tingkat di atas lokasi file)
scripts_root = script_path.parent.parent 
sys.path.append(str(scripts_root))

try:
    # Menggunakan impor bergaya paket.
    from data_acquisition.population_merger import merge_population_data
except ImportError:
    # Jika impor gagal, tampilkan pesan error yang lebih spesifik.
    print("Error: Could not import 'merge_population_data'.")
    print(f"Please ensure '{scripts_root / 'data_acquisition' / 'population_merger.py'}' exists.")
    sys.exit(1)


def main():
    """
    Menjalankan proses penggabungan data.
    """
    # --- SOLUSI SIMPLE: Gunakan relative path dari working directory ---
    # Asumsi: Script dijalankan dari root project D:\COVIDER>
    
    # Input Files (relative to current working directory)
    POPULATION_INPUT = Path('data/raw/worldpop2025.csv')
    INFO_INPUT = Path('data/raw/countries_continents_codes_flags_url.csv')
    
    # Output File
    OUTPUT_FILE = Path('data/processed/world_population_merged.csv')
    
    print("--- Starting Data Merge Process ---")
    
    # Tampilkan jalur yang digunakan
    print(f"Population Path: {POPULATION_INPUT}")
    print(f"Info Path: {INFO_INPUT}")
    print(f"Output Path: {OUTPUT_FILE}")
    
    # Pastikan direktori output ada
    output_dir = OUTPUT_FILE.parent
    if not output_dir.exists():
        output_dir.mkdir(parents=True)
        print(f"Created output directory: {output_dir}")
    
    # Verifikasi file input ada sebelum melanjutkan
    if not POPULATION_INPUT.exists():
        print(f"Error: Population file not found: {POPULATION_INPUT}")
        print("Please make sure you're running the script from D:\\COVIDER directory")
        return
    
    if not INFO_INPUT.exists():
        print(f"Error: Info file not found: {INFO_INPUT}")
        print("Please make sure you're running the script from D:\\COVIDER directory")
        return
    
    # Panggil fungsi penggabungan dengan path
    merge_population_data(
        str(POPULATION_INPUT),
        str(INFO_INPUT),
        str(OUTPUT_FILE)
    )
    
    print("--- Data Merge Process Finished ---")

if __name__ == '__main__':
    main()