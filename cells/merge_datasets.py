"""
Merge Datasets Module
----------------------
Creates useful merged datasets for exploratory data analysis.
"""

import pandas as pd
import numpy as np

def create_student_master(datasets):
    """
    Create master student dataset with demographics, registration, and final results.
    
    Parameters:
    -----------
    datasets : dict
        Dictionary containing DataFrames
    
    Returns:
    --------
    DataFrame : Master student dataset
    """
    print("Creating master student dataset...")
    print("=" * 60)
    
    # Start with student info (demographics and results)
    if 'student_info' not in datasets or datasets['student_info'] is None:
        print("ERROR: student_info not found")
        return None
    
    student_master = datasets['student_info'].copy()
    print(f"Starting with student_info: {student_master.shape}")
    
    # Merge with registration information
    if 'student_registration' in datasets and datasets['student_registration'] is not None:
        registration = datasets['student_registration'].copy()
        
        student_master = student_master.merge(
            registration,
            on=['code_module', 'code_presentation', 'id_student'],
            how='left'
        )
        print(f"After merging registration: {student_master.shape}")
    
    # Add course information (module presentation length)
    if 'courses' in datasets and datasets['courses'] is not None:
        courses = datasets['courses'].copy()
        
        student_master = student_master.merge(
            courses,
            on=['code_module', 'code_presentation'],
            how='left'
        )
        print(f"After merging courses: {student_master.shape}")
    
    print(f"\nFinal master dataset: {student_master.shape[0]:,} rows × {student_master.shape[1]} columns")
    print(f"Columns: {', '.join(student_master.columns.tolist())}")
    
    return student_master


def create_assessment_performance(datasets):
    """
    Create dataset with assessment definitions and student performance.
    
    Parameters:
    -----------
    datasets : dict
        Dictionary containing DataFrames
    
    Returns:
    --------
    DataFrame : Assessment performance dataset
    """
    print("\n" + "=" * 60)
    print("Creating assessment performance dataset...")
    print("=" * 60)
    
    if 'assessments' not in datasets or datasets['assessments'] is None:
        print("ERROR: assessments not found")
        return None
    
    if 'student_assessment' not in datasets or datasets['student_assessment'] is None:
        print("ERROR: student_assessment not found")
        return None
    
    # Start with student assessment (actual scores)
    assessment_perf = datasets['student_assessment'].copy()
    print(f"Starting with student_assessment: {assessment_perf.shape}")
    
    # Merge with assessment definitions (type, date, weight)
    assessments = datasets['assessments'].copy()
    
    assessment_perf = assessment_perf.merge(
        assessments,
        on='id_assessment',
        how='left'
    )
    print(f"After merging assessments: {assessment_perf.shape}")
    
    # Add calculated fields
    assessment_perf['pass_status'] = assessment_perf['score'].apply(
        lambda x: 'Pass' if pd.notna(x) and x >= 40 else ('Fail' if pd.notna(x) else 'Missing')
    )
    
    # Calculate submission timing (early/on-time/late)
    assessment_perf['submission_timing'] = np.where(
        assessment_perf['date'].isna(),
        'No Due Date',
        np.where(
            assessment_perf['date_submitted'] <= assessment_perf['date'],
            'On Time',
            'Late'
        )
    )
    
    # Calculate days early/late
    assessment_perf['days_difference'] = assessment_perf['date_submitted'] - assessment_perf['date']
    
    print(f"\nFinal assessment performance dataset: {assessment_perf.shape[0]:,} rows × {assessment_perf.shape[1]} columns")
    
    return assessment_perf


def create_vle_interactions(datasets, use_sample=True):
    """
    Create dataset with VLE material definitions and student interactions.
    
    Parameters:
    -----------
    datasets : dict
        Dictionary containing DataFrames
    use_sample : bool
        Whether to use sampled VLE data
    
    Returns:
    --------
    DataFrame : VLE interactions dataset
    """
    print("\n" + "=" * 60)
    print("Creating VLE interactions dataset...")
    print("=" * 60)
    
    if 'vle' not in datasets or datasets['vle'] is None:
        print("ERROR: vle not found")
        return None
    
    # Determine which VLE student data to use
    vle_key = 'student_vle_sampled' if use_sample and 'student_vle_sampled' in datasets else 'student_vle'
    
    if vle_key not in datasets or datasets[vle_key] is None:
        print(f"ERROR: {vle_key} not found")
        return None
    
    # Start with student VLE interactions
    vle_interactions = datasets[vle_key].copy()
    print(f"Starting with {vle_key}: {vle_interactions.shape}")
    
    # Merge with VLE material definitions
    vle = datasets['vle'].copy()
    
    vle_interactions = vle_interactions.merge(
        vle,
        on=['id_site', 'code_module', 'code_presentation'],
        how='left'
    )
    print(f"After merging vle: {vle_interactions.shape}")
    
    print(f"\nFinal VLE interactions dataset: {vle_interactions.shape[0]:,} rows × {vle_interactions.shape[1]} columns")
    
    return vle_interactions


def create_student_assessment_summary(assessment_perf):
    """
    Create summary of each student's assessment performance.
    
    Parameters:
    -----------
    assessment_perf : DataFrame
        Assessment performance dataset
    
    Returns:
    --------
    DataFrame : Student assessment summary
    """
    print("\n" + "=" * 60)
    print("Creating student assessment summary...")
    print("=" * 60)
    
    if assessment_perf is None:
        print("ERROR: assessment_perf is None")
        return None
    
    # Group by student, module, and presentation
    summary = assessment_perf.groupby(['id_student', 'code_module', 'code_presentation']).agg({
        'id_assessment': 'count',  # Number of assessments taken
        'score': ['mean', 'median', 'std', 'min', 'max'],  # Score statistics
        'is_banked': 'sum',  # Number of banked assessments
        'date_submitted': ['min', 'max']  # First and last submission dates
    }).reset_index()
    
    # Flatten column names
    summary.columns = [
        'id_student', 'code_module', 'code_presentation',
        'num_assessments', 'avg_score', 'median_score', 'std_score', 'min_score', 'max_score',
        'num_banked', 'first_submission', 'last_submission'
    ]
    
    # Calculate submission span (days between first and last submission)
    summary['submission_span_days'] = summary['last_submission'] - summary['first_submission']
    
    # Count late submissions
    late_counts = assessment_perf[assessment_perf['submission_timing'] == 'Late'].groupby(
        ['id_student', 'code_module', 'code_presentation']
    ).size().reset_index(name='num_late_submissions')
    
    summary = summary.merge(late_counts, on=['id_student', 'code_module', 'code_presentation'], how='left')
    summary['num_late_submissions'] = summary['num_late_submissions'].fillna(0).astype(int)
    
    print(f"Student assessment summary: {summary.shape[0]:,} rows × {summary.shape[1]} columns")
    
    return summary


def create_student_vle_summary(vle_interactions):
    """
    Create summary of each student's VLE engagement.
    
    Parameters:
    -----------
    vle_interactions : DataFrame
        VLE interactions dataset
    
    Returns:
    --------
    DataFrame : Student VLE summary
    """
    print("\n" + "=" * 60)
    print("Creating student VLE summary...")
    print("=" * 60)
    
    if vle_interactions is None:
        print("ERROR: vle_interactions is None")
        return None
    
    # Group by student, module, and presentation
    summary = vle_interactions.groupby(['id_student', 'code_module', 'code_presentation']).agg({
        'sum_click': ['sum', 'mean', 'median', 'max'],  # Click statistics
        'id_site': 'nunique',  # Number of unique sites accessed
        'date': ['min', 'max', 'nunique'],  # First access, last access, days active
        'activity_type': lambda x: x.mode()[0] if len(x.mode()) > 0 else None  # Most common activity type
    }).reset_index()
    
    # Flatten column names
    summary.columns = [
        'id_student', 'code_module', 'code_presentation',
        'total_clicks', 'avg_clicks_per_day', 'median_clicks_per_day', 'max_clicks_per_day',
        'unique_sites_accessed', 'first_access_date', 'last_access_date', 'days_active',
        'most_common_activity_type'
    ]
    
    # Calculate engagement span
    summary['engagement_span_days'] = summary['last_access_date'] - summary['first_access_date']
    
    print(f"Student VLE summary: {summary.shape[0]:,} rows × {summary.shape[1]} columns")
    
    return summary


def create_complete_student_profile(student_master, assessment_summary, vle_summary):
    """
    Create complete student profile by merging all summaries.
    
    Parameters:
    -----------
    student_master : DataFrame
        Master student dataset
    assessment_summary : DataFrame
        Student assessment summary
    vle_summary : DataFrame
        Student VLE summary
    
    Returns:
    --------
    DataFrame : Complete student profile
    """
    print("\n" + "=" * 60)
    print("Creating complete student profile...")
    print("=" * 60)
    
    if student_master is None:
        print("ERROR: student_master is None")
        return None
    
    profile = student_master.copy()
    print(f"Starting with student_master: {profile.shape}")
    
    # Merge assessment summary
    if assessment_summary is not None:
        profile = profile.merge(
            assessment_summary,
            on=['id_student', 'code_module', 'code_presentation'],
            how='left'
        )
        print(f"After merging assessment summary: {profile.shape}")
    
    # Merge VLE summary
    if vle_summary is not None:
        profile = profile.merge(
            vle_summary,
            on=['id_student', 'code_module', 'code_presentation'],
            how='left'
        )
        print(f"After merging VLE summary: {profile.shape}")
    
    print(f"\nFinal complete student profile: {profile.shape[0]:,} rows × {profile.shape[1]} columns")
    
    return profile


# Main execution function
def run(datasets, use_sample_vle=True):
    """
    Run the complete dataset merging pipeline.
    
    Parameters:
    -----------
    datasets : dict
        Dictionary containing DataFrames
    use_sample_vle : bool
        Whether to use sampled VLE data
    
    Returns:
    --------
    dict : Dictionary containing all merged datasets
    """
    merged_datasets = {}
    
    # 1. Create master student dataset
    merged_datasets['student_master'] = create_student_master(datasets)
    
    # 2. Create assessment performance dataset
    merged_datasets['assessment_performance'] = create_assessment_performance(datasets)
    
    # 3. Create VLE interactions dataset
    merged_datasets['vle_interactions'] = create_vle_interactions(datasets, use_sample_vle)
    
    # 4. Create student assessment summary
    merged_datasets['student_assessment_summary'] = create_student_assessment_summary(
        merged_datasets['assessment_performance']
    )
    
    # 5. Create student VLE summary
    merged_datasets['student_vle_summary'] = create_student_vle_summary(
        merged_datasets['vle_interactions']
    )
    
    # 6. Create complete student profile
    merged_datasets['student_profile_complete'] = create_complete_student_profile(
        merged_datasets['student_master'],
        merged_datasets['student_assessment_summary'],
        merged_datasets['student_vle_summary']
    )
    
    print("\n" + "=" * 60)
    print("SUMMARY OF MERGED DATASETS")
    print("=" * 60)
    for name, df in merged_datasets.items():
        if df is not None:
            print(f"{name}: {df.shape[0]:,} rows × {df.shape[1]} columns")
    
    print("\n" + "=" * 60)
    print("Dataset merging complete!")
    print("=" * 60)
    
    return merged_datasets


if __name__ == "__main__":
    print("This module requires datasets to be loaded and preprocessed first.")
    print("Please run previous preprocessing steps first,")
    print("then pass the datasets to this module.")

