"""
Load Data Module
-----------------
Loads all CSV files from the anonymised data directory and provides basic information.
"""

import pandas as pd
import os
from pathlib import Path

def load_all_data(data_dir='.'):
    """
    Load all CSV files into pandas DataFrames.
    
    Parameters:
    -----------
    data_dir : str
        Directory containing the CSV files (default is current directory)
    
    Returns:
    --------
    dict : Dictionary containing all loaded DataFrames
    """
    # Define all data files
    data_files = {
        'courses': 'courses.csv',
        'assessments': 'assessments.csv',
        'vle': 'vle.csv',
        'student_info': 'studentInfo.csv',
        'student_assessment': 'studentAssessment.csv',
        'student_registration': 'studentRegistration.csv',
        'student_vle': 'studentVle.csv'
    }
    
    # Load all datasets
    datasets = {}
    print("Loading datasets...")
    print("=" * 60)
    
    for name, filename in data_files.items():
        filepath = os.path.join(data_dir, filename)
        try:
            # For very large files, show progress
            if name == 'student_vle':
                print(f"\nLoading {filename} (this may take a while)...")
                datasets[name] = pd.read_csv(filepath)
            else:
                datasets[name] = pd.read_csv(filepath)
                print(f"✓ Loaded {filename}")
        except Exception as e:
            print(f"✗ Error loading {filename}: {e}")
            datasets[name] = None
    
    return datasets


def display_data_info(datasets):
    """
    Display basic information about all loaded datasets.
    
    Parameters:
    -----------
    datasets : dict
        Dictionary containing DataFrames
    """
    print("\n" + "=" * 60)
    print("DATASET INFORMATION")
    print("=" * 60)
    
    for name, df in datasets.items():
        if df is not None:
            print(f"\n{name.upper().replace('_', ' ')}")
            print("-" * 60)
            print(f"Shape: {df.shape[0]:,} rows × {df.shape[1]} columns")
            print(f"Memory usage: {df.memory_usage(deep=True).sum() / 1024**2:.2f} MB")
            print(f"Columns: {', '.join(df.columns.tolist())}")
            
            # Show first few rows
            print("\nFirst 3 rows:")
            print(df.head(3).to_string())
        else:
            print(f"\n{name.upper()}: Failed to load")


def perform_initial_checks(datasets):
    """
    Perform initial data quality checks.
    
    Parameters:
    -----------
    datasets : dict
        Dictionary containing DataFrames
    
    Returns:
    --------
    dict : Dictionary containing quality check results
    """
    print("\n" + "=" * 60)
    print("INITIAL DATA QUALITY CHECKS")
    print("=" * 60)
    
    results = {}
    
    for name, df in datasets.items():
        if df is None:
            continue
            
        print(f"\n{name.upper().replace('_', ' ')}")
        print("-" * 60)
        
        # Check for duplicates
        duplicates = df.duplicated().sum()
        print(f"Duplicate rows: {duplicates:,}")
        
        # Check for missing values (including empty strings)
        missing_counts = {}
        for col in df.columns:
            # Count both NaN and empty strings
            missing = df[col].isna().sum()
            empty_strings = (df[col] == '').sum() if df[col].dtype == 'object' else 0
            total_missing = missing + empty_strings
            if total_missing > 0:
                missing_counts[col] = {
                    'count': total_missing,
                    'percentage': (total_missing / len(df)) * 100
                }
        
        if missing_counts:
            print("Missing/Empty values:")
            for col, stats in missing_counts.items():
                print(f"  - {col}: {stats['count']:,} ({stats['percentage']:.2f}%)")
        else:
            print("No missing or empty values detected")
        
        # Store results
        results[name] = {
            'shape': df.shape,
            'duplicates': duplicates,
            'missing_values': missing_counts
        }
    
    return results


# Main execution function
def run(data_dir='.'):
    """
    Run the complete data loading pipeline.
    
    Parameters:
    -----------
    data_dir : str
        Directory containing the CSV files
    
    Returns:
    --------
    tuple : (datasets dict, quality_check_results dict)
    """
    datasets = load_all_data(data_dir)
    display_data_info(datasets)
    quality_results = perform_initial_checks(datasets)
    
    print("\n" + "=" * 60)
    print("Data loading complete!")
    print("=" * 60)
    
    return datasets, quality_results


if __name__ == "__main__":
    # When run directly, execute with current directory
    datasets, results = run()

