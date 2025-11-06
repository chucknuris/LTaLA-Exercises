"""
Fix Data Types Module
----------------------
Converts columns to appropriate data types and fixes inconsistencies.
"""

import pandas as pd
import numpy as np

def fix_imd_band(df):
    """
    Fix IMD band inconsistency (e.g., "10-20" -> "10-20%").
    
    Parameters:
    -----------
    df : DataFrame
        Student info DataFrame
    
    Returns:
    --------
    DataFrame : DataFrame with fixed imd_band
    """
    if 'imd_band' not in df.columns:
        return df
    
    df = df.copy()
    
    # Fix "10-20" to "10-20%"
    mask = df['imd_band'] == '10-20'
    if mask.any():
        count = mask.sum()
        df.loc[mask, 'imd_band'] = '10-20%'
        print(f"Fixed {count:,} instances of '10-20' to '10-20%' in imd_band")
    
    return df


def convert_numeric_columns(datasets):
    """
    Convert numeric columns that are stored as strings to appropriate numeric types.
    
    Parameters:
    -----------
    datasets : dict
        Dictionary containing DataFrames
    
    Returns:
    --------
    dict : Dictionary with converted DataFrames
    """
    print("Converting numeric columns...")
    print("=" * 60)
    
    converted_datasets = {}
    
    # Define numeric columns for each dataset
    numeric_conversions = {
        'courses': {
            'module_presentation_length': 'int64'
        },
        'assessments': {
            'id_assessment': 'int64',
            'date': 'float64',  # Float because of NaN values
            'weight': 'int64'
        },
        'vle': {
            'id_site': 'int64',
            'week_from': 'float64',  # Float because of NaN values
            'week_to': 'float64'     # Float because of NaN values
        },
        'student_info': {
            'id_student': 'int64',
            'num_of_prev_attempts': 'int64',
            'studied_credits': 'int64'
        },
        'student_assessment': {
            'id_assessment': 'int64',
            'id_student': 'int64',
            'date_submitted': 'float64',  # Float because of potential NaN
            'is_banked': 'int64',
            'score': 'float64'  # Float because of potential NaN
        },
        'student_registration': {
            'id_student': 'int64',
            'date_registration': 'int64',
            'date_unregistration': 'float64'  # Float because of NaN values
        },
        'student_vle': {
            'id_student': 'int64',
            'id_site': 'int64',
            'date': 'int64',
            'sum_click': 'int64'
        }
    }
    
    for name, df in datasets.items():
        if df is None:
            converted_datasets[name] = None
            continue
        
        df_converted = df.copy()
        
        # Apply numeric conversions
        if name in numeric_conversions:
            print(f"\n{name.upper().replace('_', ' ')}")
            print("-" * 60)
            
            for col, dtype in numeric_conversions[name].items():
                if col in df_converted.columns:
                    try:
                        original_dtype = df_converted[col].dtype
                        df_converted[col] = pd.to_numeric(df_converted[col], errors='coerce')
                        df_converted[col] = df_converted[col].astype(dtype)
                        print(f"  {col}: {original_dtype} → {dtype}")
                    except Exception as e:
                        print(f"  {col}: Conversion failed - {e}")
        
        converted_datasets[name] = df_converted
    
    print("\nNumeric conversion complete!")
    return converted_datasets


def convert_categorical_columns(datasets):
    """
    Convert categorical columns to category dtype for memory efficiency.
    
    Parameters:
    -----------
    datasets : dict
        Dictionary containing DataFrames
    
    Returns:
    --------
    dict : Dictionary with converted DataFrames
    """
    print("\n" + "=" * 60)
    print("Converting categorical columns...")
    print("=" * 60)
    
    converted_datasets = {}
    
    # Define categorical columns for each dataset
    categorical_columns = {
        'courses': ['code_module', 'code_presentation'],
        'assessments': ['code_module', 'code_presentation', 'assessment_type'],
        'vle': ['code_module', 'code_presentation', 'activity_type'],
        'student_info': [
            'code_module', 'code_presentation', 'gender', 'region',
            'highest_education', 'imd_band', 'age_band', 'disability', 'final_result'
        ],
        'student_assessment': [],  # No categorical columns (IDs should stay numeric)
        'student_registration': ['code_module', 'code_presentation'],
        'student_vle': ['code_module', 'code_presentation']
    }
    
    for name, df in datasets.items():
        if df is None:
            converted_datasets[name] = None
            continue
        
        df_converted = df.copy()
        
        # Calculate memory before
        memory_before = df_converted.memory_usage(deep=True).sum() / 1024**2
        
        # Apply categorical conversions
        if name in categorical_columns:
            cols_to_convert = categorical_columns[name]
            converted_count = 0
            
            for col in cols_to_convert:
                if col in df_converted.columns:
                    df_converted[col] = df_converted[col].astype('category')
                    converted_count += 1
            
            # Calculate memory after
            memory_after = df_converted.memory_usage(deep=True).sum() / 1024**2
            memory_saved = memory_before - memory_after
            
            if converted_count > 0:
                print(f"\n{name.upper().replace('_', ' ')}")
                print(f"  Converted {converted_count} columns to category")
                print(f"  Memory: {memory_before:.2f} MB → {memory_after:.2f} MB")
                print(f"  Saved: {memory_saved:.2f} MB ({memory_saved/memory_before*100:.1f}%)")
        
        converted_datasets[name] = df_converted
    
    print("\nCategorical conversion complete!")
    return converted_datasets


def display_dtype_summary(datasets):
    """
    Display summary of data types for all datasets.
    
    Parameters:
    -----------
    datasets : dict
        Dictionary containing DataFrames
    """
    print("\n" + "=" * 60)
    print("DATA TYPE SUMMARY")
    print("=" * 60)
    
    for name, df in datasets.items():
        if df is None:
            continue
        
        print(f"\n{name.upper().replace('_', ' ')}")
        print("-" * 60)
        
        # Group columns by dtype
        dtype_groups = df.dtypes.value_counts()
        for dtype, count in dtype_groups.items():
            print(f"  {str(dtype):20s}: {count:2d} columns")
        
        # Show total memory
        memory = df.memory_usage(deep=True).sum() / 1024**2
        print(f"  Total memory: {memory:.2f} MB")


# Main execution function
def run(datasets):
    """
    Run the complete data type fixing pipeline.
    
    Parameters:
    -----------
    datasets : dict
        Dictionary containing DataFrames
    
    Returns:
    --------
    dict : Dictionary with fixed data types
    """
    # Fix specific inconsistencies (e.g., imd_band)
    print("Fixing data inconsistencies...")
    print("=" * 60)
    
    cleaned_datasets = {}
    for name, df in datasets.items():
        if df is None:
            cleaned_datasets[name] = None
            continue
        
        if name == 'student_info':
            cleaned_datasets[name] = fix_imd_band(df)
        else:
            cleaned_datasets[name] = df.copy()
    
    # Convert numeric columns
    cleaned_datasets = convert_numeric_columns(cleaned_datasets)
    
    # Convert categorical columns
    cleaned_datasets = convert_categorical_columns(cleaned_datasets)
    
    # Display summary
    display_dtype_summary(cleaned_datasets)
    
    print("\n" + "=" * 60)
    print("Data type fixing complete!")
    print("=" * 60)
    
    return cleaned_datasets


if __name__ == "__main__":
    print("This module requires datasets to be loaded first.")
    print("Please run 01_load_data.py and 02_handle_missing.py first,")
    print("then pass the datasets to this module.")

