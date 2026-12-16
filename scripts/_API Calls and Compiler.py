import os
import platform
import random
import subprocess
import sys
import time
from pathlib import Path


def combine_excel_workbooks(parent_dir, excel_subfolder=None):
    """Combines all XLSX files in the designated subfolder into dailyCombined.xlsx."""

    output_filename = "dailyCombined.xlsx"

    # Identify the Excel folder
    if excel_subfolder:
        excel_dir = Path(excel_subfolder)

        if not excel_dir.is_absolute():
            excel_dir = parent_dir / excel_dir

    else:
        # Automatically find subfolders containing XLSX files
        candidate_dirs = [
            folder for folder in parent_dir.iterdir()
            if folder.is_dir()
            and any(
                file.suffix.lower() == ".xlsx"
                and file.name.lower() != output_filename.lower()
                and not file.name.startswith("~$")
                for file in folder.glob("*.xlsx")
            )
        ]

        if len(candidate_dirs) == 0:
            print("\n[Error] No subfolder containing Excel files was found.")
            return

        if len(candidate_dirs) > 1:
            print("\n[Error] Multiple subfolders containing Excel files were found:")
            for folder in candidate_dirs:
                print(f"  - {folder.name}")
            print("Please specify the correct folder using excel_subfolder.")
            return

        excel_dir = candidate_dirs[0]

    if not excel_dir.exists() or not excel_dir.is_dir():
        print(f"\n[Error] Excel directory does not exist: {excel_dir}")
        return

    # Find all Excel files, excluding the consolidated output and temporary files
    all_files = sorted([
        file for file in excel_dir.glob("*.xlsx")
        if file.name.lower() != output_filename.lower()
        and not file.name.startswith("~$")
    ])

    if not all_files:
        print(f"\nNo Excel files found to combine in: {excel_dir}")
        return

    print("\n" + "=" * 70)
    print("STARTING EXCEL WORKBOOK CONSOLIDATION")
    print("=" * 70)

    print(f"Excel Directory: {excel_dir}")
    print(f"Found {len(all_files)} files to combine:")

    for file in all_files:
        print(f"  - {file.name}")

    # Import pandas for Excel processing
    try:
        import pandas as pd
    except ImportError:
        print("\n[Error] Pandas is not installed in the active Python environment.")
        return

    # Read and collect dataframes from each workbook
    dataframes = []

    for file in all_files:
        try:
            df = pd.read_excel(file)
            dataframes.append(df)
            print(f"Successfully read: {file.name}")

        except Exception as e:
            print(f"Error reading {file.name}: {e}")

    # Combine all dataframes and export to Excel
    if dataframes:
        try:
            combined_df = pd.concat(dataframes, ignore_index=True)

            output_path = excel_dir / output_filename

            # Export plain, unformatted cells for Power Query
            combined_df.to_excel(output_path, index=False)

            print("\n" + "=" * 70)
            print("EXCEL CONSOLIDATION SUCCESSFUL!")
            print(f"Output File: {output_path}")
            print(f"Total Rows: {len(combined_df):,}")
            print(f"Total Columns: {len(combined_df.columns):,}")
            print("=" * 70)

        except Exception as e:
            print(f"\n[Error] Unable to create consolidated workbook: {e}")

    else:
        print("\nNo valid Excel data was found to combine.")


def run_sports_api_scripts(
    target_dir: str = None,
    min_pause: float = 8.0,
    max_pause: float = 13.0,
    consolidation_delay: int = 5,
    excel_subfolder: str = None
):
    """Executes all Python scripts in randomized order, pauses between
    executions with millisecond precision, consolidates Excel workbooks,
    and automatically opens 'LiveSports_API_ETL_Pipeline.xlsx' from the parent folder.
    """

    # Default to the directory where this master script is saved (Python API)
    if target_dir is None:
        folder_path = Path(__file__).parent.resolve()
    else:
        folder_path = Path(target_dir).expanduser().resolve()

    if not folder_path.exists() or not folder_path.is_dir():
        print(f"[Error] The directory does not exist: {folder_path}")
        return

    if min_pause < 0 or max_pause < min_pause:
        print("[Error] Invalid random pause interval.")
        return

    current_script = Path(__file__).resolve()

    # Find all Python scripts, excluding this master script
    py_files = [
        file for file in folder_path.glob("*.py")
        if file.resolve() != current_script
    ]

    if not py_files:
        print(f"No Python script files found in: {folder_path}")
        return

    # Randomize execution order
    random.shuffle(py_files)

    print("=" * 70)
    print("STARTING SPORTS API SCRIPT EXECUTION")
    print("=" * 70)
    print(f"Target Directory: {folder_path}")
    print(f"Found {len(py_files)} script(s) to execute.")
    print(f"Pause Interval: {min_pause} to {max_pause} seconds (with millisecond precision).")
    print("Execution Order: Randomized")
    print("=" * 70 + "\n")

    # Execute each sports API script
    for index, script_path in enumerate(py_files, 1):

        print(
            f"[{index}/{len(py_files)}] Running: {script_path.name}"
            f" ({time.strftime('%Y-%m-%d %H:%M:%S')})"
        )

        start_time = time.time()

        try:
            # Execute using the active Python environment
            result = subprocess.run(
                [sys.executable, str(script_path)],
                check=False,
                text=True
            )

            elapsed_time = time.time() - start_time

            if result.returncode == 0:
                print(
                    f"-> Finished {script_path.name} successfully in"
                    f" {elapsed_time:.2f}s.\n"
                )

            else:
                print(
                    f"-> Warning: {script_path.name} exited with error code"
                    f" {result.returncode} after {elapsed_time:.2f}s.\n"
                )

        except Exception as e:
            print(f"-> Error occurred while running {script_path.name}: {e}\n")

        # Random pause between scripts with millisecond precision (skip after final script)
        if index < len(py_files):
            pause_seconds = random.uniform(min_pause, max_pause)
            pause_ms = int(pause_seconds * 1000)

            print(f"--- Pausing for {pause_seconds:.3f} seconds ({pause_ms:,} ms)... ---\n")

            time.sleep(pause_seconds)

    # All sports API scripts have finished
    print("=" * 70)
    print("ALL SPORTS API SCRIPTS HAVE COMPLETED EXECUTION.")
    print("=" * 70)

    # Wait before starting Excel consolidation
    print(
        f"\n--- Waiting {consolidation_delay} seconds before "
        "Excel consolidation... ---\n"
    )

    time.sleep(consolidation_delay)

    # Combine Excel workbooks
    combine_excel_workbooks(
        parent_dir=folder_path,
        excel_subfolder=excel_subfolder
    )

    # --- Auto-open parent folder's Power Query Excel file after 5 seconds ---
    print("\n--- Waiting 5 seconds before opening LiveSports_API_ETL_Pipeline.xlsx... ---")
    time.sleep(5)

    # folder_path is 'Python API', so parent.parent would be two levels up, 
    # but parent is 'Live Sports Viewing Schedule' where the file lives.
    power_query_file = folder_path.parent / "LiveSports_API_ETL_Pipeline.xlsx"

    print(f"Opening: {power_query_file}")
    try:
        if power_query_file.exists():
            if platform.system() == "Windows":
                os.startfile(power_query_file)
            elif platform.system() == "Darwin":  # macOS
                subprocess.run(["open", str(power_query_file)])
            else:  # Linux
                subprocess.run(["xdg-open", str(power_query_file)])
            print("-> Workbook opened successfully.")
        else:
            print(f"-> Error: Could not find file at {power_query_file}")
    except Exception as e:
        print(f"-> Warning: Could not automatically open the file: {e}")

    # Final completion message
    print("\n" + "=" * 70)
    print("MASTER PROCESS COMPLETED!")
    print("=" * 70)


if __name__ == "__main__":

    # Optional: Specify an absolute path to your sports API scripts folder
    # TARGET_DIR = r"C:\Users\matth\Desktop\Live Sports Viewing Schedule\Python API"

    # Optional: Specify the Excel subfolder name if automatic detection
    # is not appropriate.
    # EXCEL_SUBFOLDER = "Your Excel Subfolder"

    run_sports_api_scripts(
        min_pause=8,
        max_pause=13,
        consolidation_delay=5,
        excel_subfolder="allSportsDataPulls"
    )