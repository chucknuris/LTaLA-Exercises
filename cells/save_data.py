"""
Save Data Module
----------------
Saves enriched datasets with features to project files.
"""

import pandas as pd
import os
from datetime import datetime

def save_enriched_data(enriched_profile, output_dir='.', formats=['csv', 'pickle']):
    """
    Save the enriched student profile with all features.
    
    Parameters:
    -----------
    enriched_profile : DataFrame
        Student profile with engineered features
    output_dir : str
        Directory to save files (default is current directory)
    formats : list
        List of formats to save: 'csv', 'pickle', 'parquet'
    
    Returns:
    --------
    dict : Dictionary with saved file paths
    """
    print("Saving enriched student profile...")
    print("=" * 60)
    
    if enriched_profile is None:
        print("ERROR: No data to save")
        return None
    
    saved_files = {}
    base_filename = 'student_profile_enriched'
    
    # Create output directory if it doesn't exist
    if output_dir != '.' and not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"Created directory: {output_dir}")
    
    # Save in requested formats
    if 'csv' in formats:
        csv_path = os.path.join(output_dir, f'{base_filename}.csv')
        enriched_profile.to_csv(csv_path, index=False)
        file_size = os.path.getsize(csv_path) / (1024**2)
        saved_files['csv'] = csv_path
        print(f"✓ Saved CSV: {csv_path} ({file_size:.2f} MB)")
    
    if 'pickle' in formats:
        pkl_path = os.path.join(output_dir, f'{base_filename}.pkl')
        enriched_profile.to_pickle(pkl_path)
        file_size = os.path.getsize(pkl_path) / (1024**2)
        saved_files['pickle'] = pkl_path
        print(f"✓ Saved Pickle: {pkl_path} ({file_size:.2f} MB)")
    
    if 'parquet' in formats:
        try:
            parquet_path = os.path.join(output_dir, f'{base_filename}.parquet')
            enriched_profile.to_parquet(parquet_path, index=False)
            file_size = os.path.getsize(parquet_path) / (1024**2)
            saved_files['parquet'] = parquet_path
            print(f"✓ Saved Parquet: {parquet_path} ({file_size:.2f} MB)")
        except ImportError:
            print("⚠ Parquet format requires 'pyarrow' or 'fastparquet' - skipping")
    
    print(f"\nSaved dataset: {enriched_profile.shape[0]:,} rows × {enriched_profile.shape[1]} columns")
    
    return saved_files


def save_merged_datasets(merged_datasets, output_dir='.', formats=['csv']):
    """
    Save all merged datasets (without features).
    
    Parameters:
    -----------
    merged_datasets : dict
        Dictionary of merged DataFrames
    output_dir : str
        Directory to save files
    formats : list
        List of formats to save
    
    Returns:
    --------
    dict : Dictionary with saved file paths
    """
    print("\n" + "=" * 60)
    print("Saving merged datasets...")
    print("=" * 60)
    
    if merged_datasets is None:
        print("ERROR: No data to save")
        return None
    
    # Create output directory if it doesn't exist
    if output_dir != '.' and not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    saved_files = {}
    
    # Datasets to save
    datasets_to_save = {
        'student_master': 'Student demographics + registration + courses',
        'assessment_performance': 'Assessment scores with metadata',
        'vle_interactions': 'VLE interactions with material info',
        'student_assessment_summary': 'Per-student assessment summary',
        'student_vle_summary': 'Per-student VLE engagement summary'
    }
    
    for dataset_name, description in datasets_to_save.items():
        if dataset_name not in merged_datasets or merged_datasets[dataset_name] is None:
            continue
        
        df = merged_datasets[dataset_name]
        print(f"\n{dataset_name}: {df.shape[0]:,} rows × {df.shape[1]} columns")
        print(f"  Description: {description}")
        
        saved_files[dataset_name] = {}
        
        if 'csv' in formats:
            csv_path = os.path.join(output_dir, f'{dataset_name}.csv')
            df.to_csv(csv_path, index=False)
            file_size = os.path.getsize(csv_path) / (1024**2)
            saved_files[dataset_name]['csv'] = csv_path
            print(f"  ✓ CSV: {file_size:.2f} MB")
        
        if 'pickle' in formats:
            pkl_path = os.path.join(output_dir, f'{dataset_name}.pkl')
            df.to_pickle(pkl_path)
            file_size = os.path.getsize(pkl_path) / (1024**2)
            saved_files[dataset_name]['pickle'] = pkl_path
            print(f"  ✓ Pickle: {file_size:.2f} MB")
    
    return saved_files


def create_data_dictionary(enriched_profile, output_dir='.'):
    """
    Create a data dictionary documenting all features.
    
    Parameters:
    -----------
    enriched_profile : DataFrame
        Student profile with engineered features
    output_dir : str
        Directory to save the dictionary
    
    Returns:
    --------
    str : Path to data dictionary file
    """
    print("\n" + "=" * 60)
    print("Creating data dictionary...")
    print("=" * 60)
    
    if enriched_profile is None:
        print("ERROR: No data provided")
        return None
    
    # Feature descriptions
    feature_descriptions = {
        # Original features
        'id_student': 'Unique student identifier',
        'code_module': 'Module code',
        'code_presentation': 'Presentation code (year + B/J)',
        'gender': 'Student gender',
        'region': 'Geographic region',
        'highest_education': 'Highest education level on entry',
        'imd_band': 'Index of Multiple Deprivation band',
        'age_band': 'Age band',
        'num_of_prev_attempts': 'Number of previous attempts at this module',
        'studied_credits': 'Total credits currently studying',
        'disability': 'Whether student has declared a disability',
        'final_result': 'Final result: Pass, Fail, Distinction, or Withdrawn',
        'date_registration': 'Days before/after course start when registered (negative = early)',
        'date_unregistration': 'Days from course start when unregistered (NaN = completed)',
        'module_presentation_length': 'Length of module presentation in days',
        
        # Assessment summary features
        'num_assessments': 'Number of assessments taken',
        'avg_score': 'Average assessment score',
        'median_score': 'Median assessment score',
        'std_score': 'Standard deviation of assessment scores',
        'min_score': 'Minimum assessment score',
        'max_score': 'Maximum assessment score',
        'num_banked': 'Number of banked assessments from previous attempts',
        'first_submission': 'Day of first assessment submission',
        'last_submission': 'Day of last assessment submission',
        'submission_span_days': 'Days between first and last submission',
        'num_late_submissions': 'Number of late submissions',
        
        # VLE summary features
        'total_clicks': 'Total VLE clicks',
        'avg_clicks_per_day': 'Average clicks per interaction day',
        'median_clicks_per_day': 'Median clicks per interaction day',
        'max_clicks_per_day': 'Maximum clicks in a single day',
        'unique_sites_accessed': 'Number of unique VLE sites accessed',
        'first_access_date': 'Day of first VLE access',
        'last_access_date': 'Day of last VLE access',
        'days_active': 'Number of unique days with VLE activity',
        'most_common_activity_type': 'Most frequently accessed activity type',
        'engagement_span_days': 'Days between first and last VLE access',
        
        # Engineered engagement features
        'click_intensity': 'Average clicks per active day',
        'engagement_level': 'Categorical engagement level based on total clicks',
        'assessment_activity': 'Number of assessments taken',
        'performance_consistency': 'Consistency of assessment scores',
        'engagement_score': 'Composite engagement score (0-1)',
        
        # Engineered performance features
        'performance_level': 'Performance category based on average score',
        'is_passing': 'Whether average score is passing (>=40)',
        'score_range': 'Range between highest and lowest scores',
        'shows_improvement': 'Whether student improved >10 points',
        'late_submission_rate': 'Proportion of submissions that were late',
        'submission_behavior': 'Submission timing behavior category',
        'risk_score': 'Composite risk score',
        'risk_level': 'Risk level category',
        
        # Engineered temporal features
        'registration_timing': 'How early/late the student registered',
        'is_early_registrant': 'Registered >14 days before start',
        'days_to_first_access': 'Days from registration to first VLE access',
        'immediate_engagement': 'Accessed VLE within 7 days of registration',
        'assessment_start_timing': 'When first assessment was submitted',
        'active_duration_pct': 'Percentage of course duration with activity',
        'sustained_engagement': 'Active for >70% of course duration',
        
        # Engineered demographic features
        'experience_level': 'Student experience level with the module',
        'is_repeating': 'Whether this is a repeat attempt',
        'study_load': 'Study load based on credits',
        'is_part_time': 'Whether studying part-time (<=120 credits)',
        'education_group': 'Simplified education level grouping',
        'age_group': 'Simplified age grouping',
        'high_deprivation_area': 'Lives in high deprivation area (IMD 0-30%)',
        
        # Engineered success features
        'is_successful': 'Whether student passed or got distinction',
        'completed_course': 'Whether student completed (didn\'t withdraw)',
        'achieved_distinction': 'Whether student achieved distinction',
        'predicted_success_score': 'Heuristic-based success prediction score',
        'predicted_success_probability': 'Normalized success probability (0-1)'
    }
    
    # Create data dictionary
    dict_data = []
    for col in enriched_profile.columns:
        dtype = str(enriched_profile[col].dtype)
        non_null = enriched_profile[col].notna().sum()
        null_pct = (enriched_profile[col].isna().sum() / len(enriched_profile)) * 100
        
        # Get unique values for categorical columns
        if enriched_profile[col].dtype == 'category' or enriched_profile[col].dtype == 'object':
            unique_vals = enriched_profile[col].nunique()
            sample_vals = ', '.join([str(x) for x in enriched_profile[col].dropna().unique()[:5]])
            if unique_vals > 5:
                sample_vals += '...'
        else:
            unique_vals = '-'
            sample_vals = f"Range: [{enriched_profile[col].min():.2f}, {enriched_profile[col].max():.2f}]"
        
        dict_data.append({
            'Column': col,
            'Type': dtype,
            'Description': feature_descriptions.get(col, 'Feature description'),
            'Non-Null Count': f"{non_null:,}",
            'Null %': f"{null_pct:.2f}%",
            'Unique Values': unique_vals,
            'Sample Values/Range': sample_vals
        })
    
    dict_df = pd.DataFrame(dict_data)
    
    # Save to CSV
    dict_path = os.path.join(output_dir, 'data_dictionary.csv')
    dict_df.to_csv(dict_path, index=False)
    print(f"✓ Data dictionary saved: {dict_path}")
    
    # Also save as readable text file
    txt_path = os.path.join(output_dir, 'data_dictionary.txt')
    with open(txt_path, 'w') as f:
        f.write("="*80 + "\n")
        f.write("DATA DICTIONARY - ENRICHED STUDENT PROFILE\n")
        f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("="*80 + "\n\n")
        f.write(f"Dataset: {enriched_profile.shape[0]:,} rows × {enriched_profile.shape[1]} columns\n\n")
        
        for _, row in dict_df.iterrows():
            f.write(f"\n{row['Column']}\n")
            f.write(f"  Type: {row['Type']}\n")
            f.write(f"  Description: {row['Description']}\n")
            f.write(f"  Non-Null: {row['Non-Null Count']} ({100-float(row['Null %'].rstrip('%')):.1f}%)\n")
            f.write(f"  {row['Sample Values/Range']}\n")
    
    print(f"✓ Text version saved: {txt_path}")
    
    return dict_path


def create_summary_report(enriched_profile, output_dir='.'):
    """
    Create a summary report of the enriched dataset.
    
    Parameters:
    -----------
    enriched_profile : DataFrame
        Student profile with engineered features
    output_dir : str
        Directory to save the report
    
    Returns:
    --------
    str : Path to summary report
    """
    print("\n" + "=" * 60)
    print("Creating summary report...")
    print("=" * 60)
    
    if enriched_profile is None:
        print("ERROR: No data provided")
        return None
    
    report_path = os.path.join(output_dir, 'data_summary_report.txt')
    
    with open(report_path, 'w') as f:
        f.write("="*80 + "\n")
        f.write("ENRICHED STUDENT PROFILE - SUMMARY REPORT\n")
        f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("="*80 + "\n\n")
        
        # Dataset overview
        f.write("DATASET OVERVIEW\n")
        f.write("-"*80 + "\n")
        f.write(f"Total records: {enriched_profile.shape[0]:,}\n")
        f.write(f"Total features: {enriched_profile.shape[1]}\n")
        f.write(f"Memory usage: {enriched_profile.memory_usage(deep=True).sum() / (1024**2):.2f} MB\n\n")
        
        # Key statistics
        if 'final_result' in enriched_profile.columns:
            f.write("\nFINAL RESULTS DISTRIBUTION\n")
            f.write("-"*80 + "\n")
            result_counts = enriched_profile['final_result'].value_counts()
            for result, count in result_counts.items():
                pct = (count / len(enriched_profile)) * 100
                f.write(f"  {result:20s}: {count:>7,} ({pct:>5.1f}%)\n")
        
        if 'engagement_level' in enriched_profile.columns:
            f.write("\nENGAGEMENT LEVELS\n")
            f.write("-"*80 + "\n")
            eng_counts = enriched_profile['engagement_level'].value_counts()
            for level, count in eng_counts.items():
                pct = (count / len(enriched_profile)) * 100
                f.write(f"  {str(level):20s}: {count:>7,} ({pct:>5.1f}%)\n")
        
        if 'risk_level' in enriched_profile.columns:
            f.write("\nRISK LEVELS\n")
            f.write("-"*80 + "\n")
            risk_counts = enriched_profile['risk_level'].value_counts()
            for level, count in risk_counts.items():
                pct = (count / len(enriched_profile)) * 100
                f.write(f"  {str(level):20s}: {count:>7,} ({pct:>5.1f}%)\n")
        
        if 'avg_score' in enriched_profile.columns:
            f.write("\nAVERAGE SCORE STATISTICS\n")
            f.write("-"*80 + "\n")
            f.write(f"  Mean: {enriched_profile['avg_score'].mean():.2f}\n")
            f.write(f"  Median: {enriched_profile['avg_score'].median():.2f}\n")
            f.write(f"  Std Dev: {enriched_profile['avg_score'].std():.2f}\n")
            f.write(f"  Min: {enriched_profile['avg_score'].min():.2f}\n")
            f.write(f"  Max: {enriched_profile['avg_score'].max():.2f}\n")
    
    print(f"✓ Summary report saved: {report_path}")
    return report_path


# Main execution function
def run(enriched_profile, merged_datasets=None, output_dir='processed_data', 
        save_formats=['csv', 'pickle'], create_dict=True, create_report=True):
    """
    Run the complete data saving pipeline.
    
    Parameters:
    -----------
    enriched_profile : DataFrame
        Student profile with all engineered features
    merged_datasets : dict, optional
        Dictionary of merged datasets to save
    output_dir : str
        Directory to save all files
    save_formats : list
        Formats to save data in: 'csv', 'pickle', 'parquet'
    create_dict : bool
        Whether to create data dictionary
    create_report : bool
        Whether to create summary report
    
    Returns:
    --------
    dict : Dictionary with all saved file paths
    """
    print("SAVING PROCESSED DATA")
    print("=" * 80)
    
    results = {}
    
    # Save enriched profile
    results['enriched_profile'] = save_enriched_data(enriched_profile, output_dir, save_formats)
    
    # Save merged datasets if provided
    if merged_datasets is not None:
        results['merged_datasets'] = save_merged_datasets(merged_datasets, output_dir, save_formats)
    
    # Create data dictionary
    if create_dict:
        results['data_dictionary'] = create_data_dictionary(enriched_profile, output_dir)
    
    # Create summary report
    if create_report:
        results['summary_report'] = create_summary_report(enriched_profile, output_dir)
    
    print("\n" + "=" * 80)
    print("DATA SAVING COMPLETE!")
    print("=" * 80)
    print(f"All files saved to: {output_dir}/")
    
    return results


if __name__ == "__main__":
    print("This module requires enriched data to be created first.")
    print("Please run all previous preprocessing steps first,")
    print("then pass the enriched_profile dataset to this module.")

