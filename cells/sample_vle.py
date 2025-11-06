"""
Sample VLE Data Module
-----------------------
Creates a stratified sample of the large studentVle.csv dataset.
"""

import pandas as pd
import numpy as np
import os

def get_vle_sample_stats(df, sample_pct=10):
    """
    Calculate statistics for VLE sampling.
    
    Parameters:
    -----------
    df : DataFrame
        Student VLE DataFrame
    sample_pct : float
        Percentage of students to sample
    
    Returns:
    --------
    dict : Sampling statistics
    """
    print("Calculating VLE sampling statistics...")
    print("=" * 60)
    
    # Original dataset stats
    total_records = len(df)
    total_students = df['id_student'].nunique()
    total_modules = df['code_module'].nunique()
    
    print(f"Original dataset:")
    print(f"  Total records: {total_records:,}")
    print(f"  Unique students: {total_students:,}")
    print(f"  Unique modules: {total_modules}")
    
    # Calculate expected sample size
    n_students_to_sample = int(total_students * sample_pct / 100)
    
    print(f"\nSampling plan:")
    print(f"  Sample percentage: {sample_pct}%")
    print(f"  Students to sample: {n_students_to_sample:,}")
    
    return {
        'total_records': total_records,
        'total_students': total_students,
        'total_modules': total_modules,
        'sample_pct': sample_pct,
        'n_students_to_sample': n_students_to_sample
    }


def create_stratified_sample(df, sample_pct=10, random_state=42):
    """
    Create stratified sample of VLE data ensuring representation across modules and presentations.
    
    Parameters:
    -----------
    df : DataFrame
        Student VLE DataFrame
    sample_pct : float
        Percentage of students to sample
    random_state : int
        Random seed for reproducibility
    
    Returns:
    --------
    DataFrame : Sampled VLE data
    """
    print("\n" + "=" * 60)
    print("Creating stratified sample...")
    print("=" * 60)
    
    np.random.seed(random_state)
    
    # Get unique students with their module and presentation
    student_context = df[['id_student', 'code_module', 'code_presentation']].drop_duplicates()
    
    print(f"Total unique student-module-presentation combinations: {len(student_context):,}")
    
    # Sample students stratified by module and presentation
    sampled_students = student_context.groupby(['code_module', 'code_presentation'], group_keys=False).apply(
        lambda x: x.sample(frac=sample_pct/100, random_state=random_state)
    )
    
    print(f"Sampled combinations: {len(sampled_students):,}")
    
    # Show sample distribution
    print("\nSample distribution by module:")
    print("-" * 60)
    module_dist = sampled_students['code_module'].value_counts().sort_index()
    for module, count in module_dist.items():
        original_count = student_context[student_context['code_module'] == module].shape[0]
        print(f"  {module}: {count:,} / {original_count:,} ({count/original_count*100:.1f}%)")
    
    # Filter original data to only include sampled students
    sampled_vle = df[df['id_student'].isin(sampled_students['id_student'])].copy()
    
    return sampled_vle, sampled_students


def compare_sample_to_original(original_df, sampled_df):
    """
    Compare sample statistics to original data.
    
    Parameters:
    -----------
    original_df : DataFrame
        Original VLE data
    sampled_df : DataFrame
        Sampled VLE data
    """
    print("\n" + "=" * 60)
    print("SAMPLE QUALITY CHECK")
    print("=" * 60)
    
    # Basic statistics
    print("\nBasic Statistics:")
    print("-" * 60)
    print(f"{'Metric':<30} {'Original':>15} {'Sample':>15} {'Ratio':>10}")
    print("-" * 60)
    
    metrics = {
        'Total records': (len(original_df), len(sampled_df)),
        'Unique students': (original_df['id_student'].nunique(), sampled_df['id_student'].nunique()),
        'Unique sites': (original_df['id_site'].nunique(), sampled_df['id_site'].nunique()),
        'Avg clicks per record': (original_df['sum_click'].mean(), sampled_df['sum_click'].mean()),
        'Total clicks': (original_df['sum_click'].sum(), sampled_df['sum_click'].sum()),
    }
    
    for metric, (orig, samp) in metrics.items():
        ratio = samp / orig if orig > 0 else 0
        print(f"{metric:<30} {orig:>15,.1f} {samp:>15,.1f} {ratio:>9.1%}")
    
    # Distribution comparison
    print("\nClick distribution comparison:")
    print("-" * 60)
    percentiles = [25, 50, 75, 90, 95, 99]
    print(f"{'Percentile':<15} {'Original':>15} {'Sample':>15} {'Diff':>10}")
    print("-" * 60)
    for p in percentiles:
        orig_val = original_df['sum_click'].quantile(p/100)
        samp_val = sampled_df['sum_click'].quantile(p/100)
        diff = samp_val - orig_val
        print(f"{p}th{'':<12} {orig_val:>15.1f} {samp_val:>15.1f} {diff:>+10.1f}")


def save_sampled_data(sampled_df, output_path='studentVle_sampled.csv'):
    """
    Save sampled data to CSV.
    
    Parameters:
    -----------
    sampled_df : DataFrame
        Sampled VLE data
    output_path : str
        Path to save the sampled data
    """
    print("\n" + "=" * 60)
    print("Saving sampled data...")
    print("=" * 60)
    
    # Save to CSV
    sampled_df.to_csv(output_path, index=False)
    
    # Calculate file sizes
    file_size_mb = os.path.getsize(output_path) / (1024**2)
    
    print(f"Saved to: {output_path}")
    print(f"File size: {file_size_mb:.2f} MB")
    print(f"Records: {len(sampled_df):,}")


# Main execution function
def run(datasets, sample_pct=10, save_sample=True, output_path='studentVle_sampled.csv', random_state=42):
    """
    Run the complete VLE sampling pipeline.
    
    Parameters:
    -----------
    datasets : dict
        Dictionary containing DataFrames
    sample_pct : float
        Percentage of students to sample
    save_sample : bool
        Whether to save the sampled data
    output_path : str
        Path to save the sampled data
    random_state : int
        Random seed for reproducibility
    
    Returns:
    --------
    tuple : (sampled_vle DataFrame, sampled_students DataFrame, statistics dict)
    """
    if 'student_vle' not in datasets or datasets['student_vle'] is None:
        print("ERROR: student_vle data not found in datasets")
        return None, None, None
    
    original_df = datasets['student_vle']
    
    # Get sampling statistics
    stats = get_vle_sample_stats(original_df, sample_pct)
    
    # Create stratified sample
    sampled_vle, sampled_students = create_stratified_sample(original_df, sample_pct, random_state)
    
    # Compare sample to original
    compare_sample_to_original(original_df, sampled_vle)
    
    # Save sampled data
    if save_sample:
        save_sampled_data(sampled_vle, output_path)
    
    # Update stats with actual sample info
    stats.update({
        'sampled_records': len(sampled_vle),
        'sampled_students': sampled_vle['id_student'].nunique(),
        'actual_sample_pct': (len(sampled_vle) / len(original_df)) * 100
    })
    
    print("\n" + "=" * 60)
    print("VLE sampling complete!")
    print("=" * 60)
    
    # Add sampled data to datasets
    datasets_with_sample = datasets.copy()
    datasets_with_sample['student_vle_sampled'] = sampled_vle
    
    return datasets_with_sample, sampled_students, stats


if __name__ == "__main__":
    print("This module requires datasets to be loaded first.")
    print("Please run previous preprocessing steps first,")
    print("then pass the datasets to this module.")

