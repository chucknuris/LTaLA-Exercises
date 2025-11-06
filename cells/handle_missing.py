"""
Handle Missing Values Module
-----------------------------
Identifies and handles missing values in the dataset, including empty strings.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

def replace_empty_strings(datasets):
    """
    Replace empty strings with np.nan across all datasets.
    
    Parameters:
    -----------
    datasets : dict
        Dictionary containing DataFrames
    
    Returns:
    --------
    dict : Dictionary with cleaned DataFrames
    """
    print("Replacing empty strings with NaN...")
    print("=" * 60)
    
    cleaned_datasets = {}
    
    for name, df in datasets.items():
        if df is None:
            cleaned_datasets[name] = None
            continue
            
        df_clean = df.copy()
        
        # Replace empty strings with NaN for object columns
        for col in df_clean.columns:
            if df_clean[col].dtype == 'object':
                empty_count = (df_clean[col] == '').sum()
                if empty_count > 0:
                    print(f"{name}.{col}: Replaced {empty_count:,} empty strings with NaN")
                df_clean[col] = df_clean[col].replace('', np.nan)
        
        cleaned_datasets[name] = df_clean
    
    print("\nEmpty string replacement complete!")
    return cleaned_datasets


def analyze_missing_patterns(datasets):
    """
    Analyze and document missing value patterns.
    
    Parameters:
    -----------
    datasets : dict
        Dictionary containing DataFrames
    
    Returns:
    --------
    dict : Dictionary containing missing value analysis
    """
    print("\n" + "=" * 60)
    print("MISSING VALUE ANALYSIS")
    print("=" * 60)
    
    analysis = {}
    
    for name, df in datasets.items():
        if df is None:
            continue
            
        print(f"\n{name.upper().replace('_', ' ')}")
        print("-" * 60)
        
        # Calculate missing values per column
        missing_info = []
        for col in df.columns:
            missing_count = df[col].isna().sum()
            if missing_count > 0:
                missing_pct = (missing_count / len(df)) * 100
                missing_info.append({
                    'column': col,
                    'missing_count': missing_count,
                    'missing_percentage': missing_pct,
                    'dtype': str(df[col].dtype)
                })
        
        if missing_info:
            missing_df = pd.DataFrame(missing_info)
            missing_df = missing_df.sort_values('missing_percentage', ascending=False)
            print(missing_df.to_string(index=False))
            
            analysis[name] = missing_df
        else:
            print("No missing values")
            analysis[name] = None
    
    return analysis


def document_missing_patterns(datasets):
    """
    Document specific patterns and likely reasons for missing values.
    
    Parameters:
    -----------
    datasets : dict
        Dictionary containing DataFrames
    """
    print("\n" + "=" * 60)
    print("MISSING VALUE PATTERNS & INSIGHTS")
    print("=" * 60)
    
    # Student Info - IMD Band
    if 'student_info' in datasets and datasets['student_info'] is not None:
        df = datasets['student_info']
        if 'imd_band' in df.columns and 'region' in df.columns:
            print("\nSTUDENT INFO - imd_band by region:")
            print("-" * 60)
            imd_missing = df[df['imd_band'].isna()]['region'].value_counts()
            print(imd_missing)
            print("Note: IMD (Index of Multiple Deprivation) is UK-specific,")
            print("so missing values for Ireland/Scotland regions are expected.")
    
    # Assessments - Date for Exams
    if 'assessments' in datasets and datasets['assessments'] is not None:
        df = datasets['assessments']
        if 'date' in df.columns and 'assessment_type' in df.columns:
            print("\nASSESSMENTS - Missing dates by assessment type:")
            print("-" * 60)
            missing_dates = df[df['date'].isna()]['assessment_type'].value_counts()
            print(missing_dates)
            print("Note: Exam dates are often scheduled at end of presentation")
            print("and may not have fixed dates in advance.")
    
    # VLE - Week ranges
    if 'vle' in datasets and datasets['vle'] is not None:
        df = datasets['vle']
        if 'week_from' in df.columns and 'week_to' in df.columns:
            print("\nVLE - Materials without week ranges:")
            print("-" * 60)
            missing_weeks = df[df['week_from'].isna() | df['week_to'].isna()]
            if len(missing_weeks) > 0:
                print(f"Count: {len(missing_weeks):,}")
                if 'activity_type' in df.columns:
                    print("\nBy activity type:")
                    print(missing_weeks['activity_type'].value_counts())
                print("Note: Some materials are available throughout the course")
                print("(e.g., homepage, resources) without specific week assignments.")
    
    # Student Registration - Unregistration
    if 'student_registration' in datasets and datasets['student_registration'] is not None:
        df = datasets['student_registration']
        if 'date_unregistration' in df.columns:
            print("\nSTUDENT REGISTRATION - Unregistration dates:")
            print("-" * 60)
            missing_unreg = df['date_unregistration'].isna().sum()
            total = len(df)
            print(f"Students with no unregistration date: {missing_unreg:,} ({missing_unreg/total*100:.1f}%)")
            print("Note: This is expected for students who completed the course.")


def visualize_missing_values(datasets, save_path=None):
    """
    Create visualizations of missing value patterns.
    
    Parameters:
    -----------
    datasets : dict
        Dictionary containing DataFrames
    save_path : str, optional
        Path to save the visualization
    
    Returns:
    --------
    matplotlib.figure.Figure : The created figure
    """
    print("\n" + "=" * 60)
    print("CREATING MISSING VALUE VISUALIZATIONS")
    print("=" * 60)
    
    # Count datasets with missing values
    datasets_with_missing = []
    for name, df in datasets.items():
        if df is not None and df.isna().any().any():
            datasets_with_missing.append(name)
    
    if not datasets_with_missing:
        print("No missing values to visualize")
        return None
    
    # Create subplots
    n_datasets = len(datasets_with_missing)
    fig, axes = plt.subplots(n_datasets, 1, figsize=(12, 4 * n_datasets))
    
    if n_datasets == 1:
        axes = [axes]
    
    for idx, name in enumerate(datasets_with_missing):
        df = datasets[name]
        
        # Calculate missing percentage per column
        missing_pct = (df.isna().sum() / len(df) * 100).sort_values(ascending=False)
        missing_pct = missing_pct[missing_pct > 0]
        
        if len(missing_pct) > 0:
            missing_pct.plot(kind='barh', ax=axes[idx], color='coral')
            axes[idx].set_xlabel('Missing Percentage (%)')
            axes[idx].set_title(f'Missing Values in {name.replace("_", " ").title()}')
            axes[idx].grid(axis='x', alpha=0.3)
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"Visualization saved to: {save_path}")
    
    print("Visualization created!")
    return fig


# Main execution function
def run(datasets, create_viz=True, save_viz=False):
    """
    Run the complete missing value handling pipeline.
    
    Parameters:
    -----------
    datasets : dict
        Dictionary containing DataFrames
    create_viz : bool
        Whether to create visualizations
    save_viz : bool
        Whether to save visualizations
    
    Returns:
    --------
    tuple : (cleaned_datasets dict, analysis dict, figure or None)
    """
    # Replace empty strings
    cleaned_datasets = replace_empty_strings(datasets)
    
    # Analyze missing patterns
    analysis = analyze_missing_patterns(cleaned_datasets)
    
    # Document patterns
    document_missing_patterns(cleaned_datasets)
    
    # Create visualizations
    fig = None
    if create_viz:
        save_path = 'missing_values_analysis.png' if save_viz else None
        fig = visualize_missing_values(cleaned_datasets, save_path)
    
    print("\n" + "=" * 60)
    print("Missing value handling complete!")
    print("=" * 60)
    
    return cleaned_datasets, analysis, fig


if __name__ == "__main__":
    print("This module requires datasets to be loaded first.")
    print("Please run 01_load_data.py first, then pass the datasets to this module.")

