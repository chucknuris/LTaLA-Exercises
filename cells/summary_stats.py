"""
Summary Statistics Module
--------------------------
Generates descriptive statistics for all datasets.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

def generate_descriptive_stats(datasets):
    """
    Generate descriptive statistics for all datasets.
    
    Parameters:
    -----------
    datasets : dict
        Dictionary containing DataFrames
    
    Returns:
    --------
    dict : Dictionary containing statistics for each dataset
    """
    print("Generating descriptive statistics...")
    print("=" * 60)
    
    all_stats = {}
    
    for name, df in datasets.items():
        if df is None:
            continue
        
        print(f"\n{name.upper().replace('_', ' ')}")
        print("-" * 60)
        
        stats = {}
        
        # Numeric columns statistics
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        if numeric_cols:
            print("\nNumeric columns:")
            numeric_stats = df[numeric_cols].describe()
            print(numeric_stats.to_string())
            stats['numeric'] = numeric_stats
        
        # Categorical columns statistics
        categorical_cols = df.select_dtypes(include=['object', 'category']).columns.tolist()
        if categorical_cols:
            print("\nCategorical columns (top 5 values):")
            cat_stats = {}
            for col in categorical_cols:
                value_counts = df[col].value_counts()
                cat_stats[col] = {
                    'unique_values': df[col].nunique(),
                    'top_values': value_counts.head(5).to_dict(),
                    'missing_count': df[col].isna().sum()
                }
                print(f"\n  {col}:")
                print(f"    Unique values: {cat_stats[col]['unique_values']}")
                print(f"    Missing: {cat_stats[col]['missing_count']}")
                print(f"    Top 5:")
                for val, count in list(cat_stats[col]['top_values'].items())[:5]:
                    pct = (count / len(df)) * 100
                    print(f"      {val}: {count:,} ({pct:.1f}%)")
            stats['categorical'] = cat_stats
        
        all_stats[name] = stats
    
    return all_stats


def analyze_categorical_distributions(datasets):
    """
    Analyze distributions of categorical variables.
    
    Parameters:
    -----------
    datasets : dict
        Dictionary containing DataFrames
    
    Returns:
    --------
    dict : Distribution analysis results
    """
    print("\n" + "=" * 60)
    print("CATEGORICAL DISTRIBUTION ANALYSIS")
    print("=" * 60)
    
    distributions = {}
    
    # Key categorical variables to analyze
    key_variables = {
        'student_info': ['final_result', 'gender', 'highest_education', 'age_band', 'disability'],
        'assessments': ['assessment_type'],
        'vle': ['activity_type'],
        'courses': ['code_module']
    }
    
    for dataset_name, variables in key_variables.items():
        if dataset_name not in datasets or datasets[dataset_name] is None:
            continue
        
        df = datasets[dataset_name]
        distributions[dataset_name] = {}
        
        print(f"\n{dataset_name.upper().replace('_', ' ')}")
        print("-" * 60)
        
        for var in variables:
            if var in df.columns:
                dist = df[var].value_counts(dropna=False)
                distributions[dataset_name][var] = dist
                
                print(f"\n{var}:")
                for val, count in dist.items():
                    pct = (count / len(df)) * 100
                    print(f"  {str(val):30s}: {count:>7,} ({pct:>5.1f}%)")
    
    return distributions


def identify_outliers(datasets, method='iqr', threshold=1.5):
    """
    Identify outliers in numeric columns.
    
    Parameters:
    -----------
    datasets : dict
        Dictionary containing DataFrames
    method : str
        Method to use ('iqr' or 'zscore')
    threshold : float
        Threshold for outlier detection (IQR multiplier or z-score threshold)
    
    Returns:
    --------
    dict : Outlier analysis results
    """
    print("\n" + "=" * 60)
    print(f"OUTLIER DETECTION (method: {method.upper()}, threshold: {threshold})")
    print("=" * 60)
    
    outlier_results = {}
    
    for name, df in datasets.items():
        if df is None:
            continue
        
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        
        # Skip ID columns
        numeric_cols = [col for col in numeric_cols if 'id' not in col.lower()]
        
        if not numeric_cols:
            continue
        
        print(f"\n{name.upper().replace('_', ' ')}")
        print("-" * 60)
        
        dataset_outliers = {}
        
        for col in numeric_cols:
            if method == 'iqr':
                Q1 = df[col].quantile(0.25)
                Q3 = df[col].quantile(0.75)
                IQR = Q3 - Q1
                lower_bound = Q1 - threshold * IQR
                upper_bound = Q3 + threshold * IQR
                
                outliers = df[(df[col] < lower_bound) | (df[col] > upper_bound)]
                
            elif method == 'zscore':
                z_scores = np.abs((df[col] - df[col].mean()) / df[col].std())
                outliers = df[z_scores > threshold]
            
            outlier_count = len(outliers)
            outlier_pct = (outlier_count / len(df)) * 100
            
            if outlier_count > 0:
                dataset_outliers[col] = {
                    'count': outlier_count,
                    'percentage': outlier_pct,
                    'min': outliers[col].min(),
                    'max': outliers[col].max()
                }
                
                print(f"{col}:")
                print(f"  Outliers: {outlier_count:,} ({outlier_pct:.2f}%)")
                print(f"  Range: [{outliers[col].min():.2f}, {outliers[col].max():.2f}]")
        
        if dataset_outliers:
            outlier_results[name] = dataset_outliers
        else:
            print("No significant outliers detected")
    
    return outlier_results


def create_correlation_matrices(datasets):
    """
    Create correlation matrices for datasets with multiple numeric columns.
    
    Parameters:
    -----------
    datasets : dict
        Dictionary containing DataFrames
    
    Returns:
    --------
    dict : Correlation matrices
    """
    print("\n" + "=" * 60)
    print("CORRELATION ANALYSIS")
    print("=" * 60)
    
    correlations = {}
    
    for name, df in datasets.items():
        if df is None:
            continue
        
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        
        # Need at least 2 numeric columns for correlation
        if len(numeric_cols) >= 2:
            print(f"\n{name.upper().replace('_', ' ')}")
            print("-" * 60)
            
            # Calculate correlation matrix
            corr_matrix = df[numeric_cols].corr()
            
            # Find strong correlations (excluding diagonal)
            strong_corrs = []
            for i in range(len(corr_matrix.columns)):
                for j in range(i+1, len(corr_matrix.columns)):
                    corr_val = corr_matrix.iloc[i, j]
                    if abs(corr_val) > 0.5:  # Strong correlation threshold
                        strong_corrs.append({
                            'var1': corr_matrix.columns[i],
                            'var2': corr_matrix.columns[j],
                            'correlation': corr_val
                        })
            
            if strong_corrs:
                print("Strong correlations (|r| > 0.5):")
                for corr in sorted(strong_corrs, key=lambda x: abs(x['correlation']), reverse=True):
                    print(f"  {corr['var1']} <-> {corr['var2']}: {corr['correlation']:.3f}")
            else:
                print("No strong correlations found")
            
            correlations[name] = corr_matrix
    
    return correlations


def visualize_key_distributions(datasets, save_path=None):
    """
    Create visualizations of key distributions.
    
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
    print("CREATING DISTRIBUTION VISUALIZATIONS")
    print("=" * 60)
    
    # Set style
    sns.set_style("whitegrid")
    
    # Create figure with subplots
    fig = plt.figure(figsize=(16, 12))
    
    plot_num = 1
    
    # 1. Final Result Distribution (Student Info)
    if 'student_info' in datasets and datasets['student_info'] is not None:
        ax = plt.subplot(3, 3, plot_num)
        df = datasets['student_info']
        if 'final_result' in df.columns:
            df['final_result'].value_counts().plot(kind='bar', ax=ax, color='steelblue')
            ax.set_title('Student Final Results')
            ax.set_xlabel('Result')
            ax.set_ylabel('Count')
            plt.setp(ax.xaxis.get_majorticklabels(), rotation=45, ha='right')
        plot_num += 1
    
    # 2. Assessment Type Distribution
    if 'assessments' in datasets and datasets['assessments'] is not None:
        ax = plt.subplot(3, 3, plot_num)
        df = datasets['assessments']
        if 'assessment_type' in df.columns:
            df['assessment_type'].value_counts().plot(kind='bar', ax=ax, color='coral')
            ax.set_title('Assessment Types')
            ax.set_xlabel('Type')
            ax.set_ylabel('Count')
            plt.setp(ax.xaxis.get_majorticklabels(), rotation=45, ha='right')
        plot_num += 1
    
    # 3. Score Distribution (Student Assessment)
    if 'student_assessment' in datasets and datasets['student_assessment'] is not None:
        ax = plt.subplot(3, 3, plot_num)
        df = datasets['student_assessment']
        if 'score' in df.columns:
            df['score'].hist(bins=50, ax=ax, color='lightgreen', edgecolor='black')
            ax.set_title('Assessment Score Distribution')
            ax.set_xlabel('Score')
            ax.set_ylabel('Frequency')
            ax.axvline(40, color='red', linestyle='--', label='Pass threshold (40)')
            ax.legend()
        plot_num += 1
    
    # 4. Gender Distribution
    if 'student_info' in datasets and datasets['student_info'] is not None:
        ax = plt.subplot(3, 3, plot_num)
        df = datasets['student_info']
        if 'gender' in df.columns:
            df['gender'].value_counts().plot(kind='pie', ax=ax, autopct='%1.1f%%', colors=['lightblue', 'pink'])
            ax.set_title('Gender Distribution')
            ax.set_ylabel('')
        plot_num += 1
    
    # 5. Age Band Distribution
    if 'student_info' in datasets and datasets['student_info'] is not None:
        ax = plt.subplot(3, 3, plot_num)
        df = datasets['student_info']
        if 'age_band' in df.columns:
            df['age_band'].value_counts().sort_index().plot(kind='bar', ax=ax, color='orange')
            ax.set_title('Age Band Distribution')
            ax.set_xlabel('Age Band')
            ax.set_ylabel('Count')
            plt.setp(ax.xaxis.get_majorticklabels(), rotation=45, ha='right')
        plot_num += 1
    
    # 6. Module Distribution
    if 'courses' in datasets and datasets['courses'] is not None:
        ax = plt.subplot(3, 3, plot_num)
        df = datasets['courses']
        if 'code_module' in df.columns:
            df['code_module'].value_counts().sort_index().plot(kind='bar', ax=ax, color='purple')
            ax.set_title('Presentations per Module')
            ax.set_xlabel('Module')
            ax.set_ylabel('Count')
        plot_num += 1
    
    # 7. VLE Activity Types
    if 'vle' in datasets and datasets['vle'] is not None:
        ax = plt.subplot(3, 3, plot_num)
        df = datasets['vle']
        if 'activity_type' in df.columns:
            df['activity_type'].value_counts().head(10).plot(kind='barh', ax=ax, color='teal')
            ax.set_title('Top 10 VLE Activity Types')
            ax.set_xlabel('Count')
            ax.set_ylabel('Activity Type')
        plot_num += 1
    
    # 8. Studied Credits Distribution
    if 'student_info' in datasets and datasets['student_info'] is not None:
        ax = plt.subplot(3, 3, plot_num)
        df = datasets['student_info']
        if 'studied_credits' in df.columns:
            df['studied_credits'].value_counts().sort_index().plot(kind='bar', ax=ax, color='brown')
            ax.set_title('Studied Credits Distribution')
            ax.set_xlabel('Credits')
            ax.set_ylabel('Count')
        plot_num += 1
    
    # 9. Previous Attempts
    if 'student_info' in datasets and datasets['student_info'] is not None:
        ax = plt.subplot(3, 3, plot_num)
        df = datasets['student_info']
        if 'num_of_prev_attempts' in df.columns:
            df['num_of_prev_attempts'].value_counts().sort_index().plot(kind='bar', ax=ax, color='navy')
            ax.set_title('Number of Previous Attempts')
            ax.set_xlabel('Attempts')
            ax.set_ylabel('Count')
        plot_num += 1
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"Visualization saved to: {save_path}")
    
    print("Visualizations created!")
    return fig


# Main execution function
def run(datasets, create_viz=True, save_viz=False):
    """
    Run the complete summary statistics pipeline.
    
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
    dict : Dictionary containing all statistical analyses
    """
    results = {}
    
    # Generate descriptive statistics
    results['descriptive_stats'] = generate_descriptive_stats(datasets)
    
    # Analyze categorical distributions
    results['distributions'] = analyze_categorical_distributions(datasets)
    
    # Identify outliers
    results['outliers'] = identify_outliers(datasets)
    
    # Create correlation matrices
    results['correlations'] = create_correlation_matrices(datasets)
    
    # Create visualizations
    if create_viz:
        save_path = 'distribution_visualizations.png' if save_viz else None
        results['figure'] = visualize_key_distributions(datasets, save_path)
    
    print("\n" + "=" * 60)
    print("Summary statistics complete!")
    print("=" * 60)
    
    return results


if __name__ == "__main__":
    print("This module requires datasets to be loaded and preprocessed first.")
    print("Please run previous preprocessing steps first,")
    print("then pass the datasets to this module.")

