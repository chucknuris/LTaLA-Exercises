"""
Feature Engineering Module
---------------------------
Creates derived features for exploratory data analysis.
"""

import pandas as pd
import numpy as np

def create_engagement_features(student_profile):
    """
    Create student engagement metrics from VLE and assessment data.
    
    Parameters:
    -----------
    student_profile : DataFrame
        Complete student profile dataset
    
    Returns:
    --------
    DataFrame : Profile with engagement features
    """
    print("Creating engagement features...")
    print("=" * 60)
    
    if student_profile is None:
        print("ERROR: student_profile is None")
        return None
    
    df = student_profile.copy()
    
    # VLE Engagement Features
    if 'total_clicks' in df.columns:
        # Click intensity (clicks per day active)
        df['click_intensity'] = np.where(
            df['days_active'] > 0,
            df['total_clicks'] / df['days_active'],
            0
        )
        
        # Engagement level categorization
        df['engagement_level'] = pd.cut(
            df['total_clicks'],
            bins=[0, 100, 500, 1000, 5000, float('inf')],
            labels=['Very Low', 'Low', 'Medium', 'High', 'Very High'],
            include_lowest=True
        )
        
        print("✓ Created VLE engagement features")
    
    # Assessment Engagement Features
    if 'num_assessments' in df.columns and 'module_presentation_length' in df.columns:
        # Assessment completion rate (assessments taken vs total available)
        # Note: This is a simplified calculation; actual total assessments would need to be joined
        df['assessment_activity'] = df['num_assessments']
        
        # Submission consistency (lower std = more consistent performance)
        if 'std_score' in df.columns:
            df['performance_consistency'] = pd.cut(
                df['std_score'].fillna(0),
                bins=[0, 10, 20, 30, float('inf')],
                labels=['Very Consistent', 'Consistent', 'Variable', 'Very Variable'],
                include_lowest=True
            )
        
        print("✓ Created assessment engagement features")
    
    # Overall engagement score (composite metric)
    if 'total_clicks' in df.columns and 'num_assessments' in df.columns:
        # Normalize both metrics to 0-1 scale
        max_clicks = df['total_clicks'].max() if df['total_clicks'].max() > 0 else 1
        max_assessments = df['num_assessments'].max() if df['num_assessments'].max() > 0 else 1
        
        df['engagement_score'] = (
            (df['total_clicks'].fillna(0) / max_clicks) * 0.6 +
            (df['num_assessments'].fillna(0) / max_assessments) * 0.4
        )
        
        print("✓ Created overall engagement score")
    
    return df


def create_performance_features(student_profile):
    """
    Create student performance metrics from assessment data.
    
    Parameters:
    -----------
    student_profile : DataFrame
        Complete student profile dataset
    
    Returns:
    --------
    DataFrame : Profile with performance features
    """
    print("\n" + "=" * 60)
    print("Creating performance features...")
    print("=" * 60)
    
    if student_profile is None:
        print("ERROR: student_profile is None")
        return None
    
    df = student_profile.copy()
    
    # Performance level based on average score
    if 'avg_score' in df.columns:
        df['performance_level'] = pd.cut(
            df['avg_score'],
            bins=[0, 40, 55, 70, 85, 100],
            labels=['Fail', 'Pass', 'Good', 'Very Good', 'Excellent'],
            include_lowest=True
        )
        
        # Pass/Fail indicator
        df['is_passing'] = df['avg_score'] >= 40
        
        print("✓ Created performance level features")
    
    # Improvement indicator (if max > min, shows improvement)
    if 'max_score' in df.columns and 'min_score' in df.columns:
        df['score_range'] = df['max_score'] - df['min_score']
        df['shows_improvement'] = df['score_range'] > 10  # Improved by more than 10 points
        
        print("✓ Created improvement features")
    
    # Late submission behavior
    if 'num_late_submissions' in df.columns and 'num_assessments' in df.columns:
        df['late_submission_rate'] = np.where(
            df['num_assessments'] > 0,
            df['num_late_submissions'] / df['num_assessments'],
            0
        )
        
        df['submission_behavior'] = pd.cut(
            df['late_submission_rate'],
            bins=[-0.01, 0, 0.25, 0.5, 1],
            labels=['Always On Time', 'Mostly On Time', 'Often Late', 'Usually Late'],
            include_lowest=True
        )
        
        print("✓ Created submission behavior features")
    
    # Risk indicator (combining multiple factors)
    risk_score = 0
    risk_factors = []
    
    if 'avg_score' in df.columns:
        risk_score += np.where(df['avg_score'] < 50, 2, np.where(df['avg_score'] < 60, 1, 0))
        risk_factors.append('avg_score')
    
    if 'late_submission_rate' in df.columns:
        risk_score += np.where(df['late_submission_rate'] > 0.5, 1, 0)
        risk_factors.append('late_submission_rate')
    
    if 'total_clicks' in df.columns:
        low_engagement_threshold = df['total_clicks'].quantile(0.25)
        risk_score += np.where(df['total_clicks'].fillna(0) < low_engagement_threshold, 1, 0)
        risk_factors.append('total_clicks')
    
    if len(risk_factors) > 0:
        df['risk_score'] = risk_score
        df['risk_level'] = pd.cut(
            df['risk_score'],
            bins=[-0.01, 0.5, 1.5, 2.5, 10],
            labels=['Low Risk', 'Medium Risk', 'High Risk', 'Very High Risk'],
            include_lowest=True
        )
        
        print(f"✓ Created risk indicators (based on {len(risk_factors)} factors)")
    
    return df


def create_temporal_features(student_profile):
    """
    Create time-based features from registration and activity data.
    
    Parameters:
    -----------
    student_profile : DataFrame
        Complete student profile dataset
    
    Returns:
    --------
    DataFrame : Profile with temporal features
    """
    print("\n" + "=" * 60)
    print("Creating temporal features...")
    print("=" * 60)
    
    if student_profile is None:
        print("ERROR: student_profile is None")
        return None
    
    df = student_profile.copy()
    
    # Registration timing
    if 'date_registration' in df.columns:
        # Categorize registration timing
        df['registration_timing'] = pd.cut(
            df['date_registration'],
            bins=[float('-inf'), -30, -7, 0, float('inf')],
            labels=['Very Early', 'Early', 'On Time', 'Late'],
            include_lowest=True
        )
        
        # Early bird indicator
        df['is_early_registrant'] = df['date_registration'] < -14
        
        print("✓ Created registration timing features")
    
    # Activity timing
    if 'first_access_date' in df.columns and 'date_registration' in df.columns:
        # Days between registration and first VLE access
        df['days_to_first_access'] = df['first_access_date'] - df['date_registration']
        
        # Immediate engagement indicator
        df['immediate_engagement'] = df['days_to_first_access'] <= 7
        
        print("✓ Created activity timing features")
    
    # Assessment timing
    if 'first_submission' in df.columns:
        # Early vs late starter
        df['assessment_start_timing'] = pd.cut(
            df['first_submission'],
            bins=[0, 20, 50, 100, float('inf')],
            labels=['Very Early', 'Early', 'Mid Course', 'Late'],
            include_lowest=True
        )
        
        print("✓ Created assessment timing features")
    
    # Engagement duration
    if 'engagement_span_days' in df.columns and 'module_presentation_length' in df.columns:
        # Percentage of course duration active
        df['active_duration_pct'] = np.where(
            df['module_presentation_length'] > 0,
            (df['engagement_span_days'] / df['module_presentation_length']) * 100,
            0
        )
        
        # Sustained engagement indicator
        df['sustained_engagement'] = df['active_duration_pct'] > 70
        
        print("✓ Created engagement duration features")
    
    return df


def create_demographic_features(student_profile):
    """
    Create derived features from demographic data.
    
    Parameters:
    -----------
    student_profile : DataFrame
        Complete student profile dataset
    
    Returns:
    --------
    DataFrame : Profile with demographic features
    """
    print("\n" + "=" * 60)
    print("Creating demographic features...")
    print("=" * 60)
    
    if student_profile is None:
        print("ERROR: student_profile is None")
        return None
    
    df = student_profile.copy()
    
    # Experience level
    if 'num_of_prev_attempts' in df.columns:
        df['experience_level'] = pd.cut(
            df['num_of_prev_attempts'],
            bins=[-0.01, 0.5, 1.5, 10],
            labels=['First Time', 'Second Attempt', 'Multiple Attempts'],
            include_lowest=True
        )
        
        df['is_repeating'] = df['num_of_prev_attempts'] > 0
        
        print("✓ Created experience level features")
    
    # Study load
    if 'studied_credits' in df.columns:
        df['study_load'] = pd.cut(
            df['studied_credits'],
            bins=[0, 60, 120, 180, float('inf')],
            labels=['Light', 'Moderate', 'Heavy', 'Very Heavy'],
            include_lowest=True
        )
        
        df['is_part_time'] = df['studied_credits'] <= 120
        
        print("✓ Created study load features")
    
    # Education level grouping
    if 'highest_education' in df.columns:
        education_mapping = {
            'No Formal quals': 'Pre-University',
            'Lower Than A Level': 'Pre-University',
            'A Level or Equivalent': 'University Entry Level',
            'HE Qualification': 'Higher Education',
            'Post Graduate Qualification': 'Post Graduate'
        }
        df['education_group'] = df['highest_education'].map(education_mapping)
        
        print("✓ Created education level groups")
    
    # Age grouping
    if 'age_band' in df.columns:
        age_mapping = {
            '0-35': 'Young Adult',
            '35-55': 'Adult',
            '55<=': 'Mature Adult'
        }
        df['age_group'] = df['age_band'].map(age_mapping)
        
        print("✓ Created age groups")
    
    # Disadvantage indicator
    if 'imd_band' in df.columns:
        # IMD bands 0-30% indicate higher deprivation
        high_deprivation = ['0-10%', '10-20%', '20-30%']
        df['high_deprivation_area'] = df['imd_band'].isin(high_deprivation)
        
        print("✓ Created socioeconomic features")
    
    return df


def create_success_indicators(student_profile):
    """
    Create indicators of student success and at-risk status.
    
    Parameters:
    -----------
    student_profile : DataFrame
        Complete student profile dataset
    
    Returns:
    --------
    DataFrame : Profile with success indicators
    """
    print("\n" + "=" * 60)
    print("Creating success indicators...")
    print("=" * 60)
    
    if student_profile is None:
        print("ERROR: student_profile is None")
        return None
    
    df = student_profile.copy()
    
    # Success indicator
    if 'final_result' in df.columns:
        df['is_successful'] = df['final_result'].isin(['Pass', 'Distinction'])
        df['completed_course'] = df['final_result'] != 'Withdrawn'
        
        # Distinction achiever
        df['achieved_distinction'] = df['final_result'] == 'Distinction'
        
        print("✓ Created success indicators")
    
    # Predicted outcome based on features (simplified heuristic)
    prediction_factors = []
    predicted_success_score = 0
    
    if 'avg_score' in df.columns:
        predicted_success_score += np.where(df['avg_score'] >= 60, 2, np.where(df['avg_score'] >= 40, 1, 0))
        prediction_factors.append('avg_score')
    
    if 'engagement_level' in df.columns:
        high_engagement = df['engagement_level'].isin(['High', 'Very High'])
        predicted_success_score += np.where(high_engagement, 1, 0)
        prediction_factors.append('engagement_level')
    
    if 'late_submission_rate' in df.columns:
        predicted_success_score += np.where(df['late_submission_rate'] < 0.3, 1, 0)
        prediction_factors.append('late_submission_rate')
    
    if len(prediction_factors) > 0:
        df['predicted_success_score'] = predicted_success_score
        
        # Normalize to probability-like score (0-1)
        max_score = len(prediction_factors) + 1  # +1 for double weight on avg_score
        df['predicted_success_probability'] = df['predicted_success_score'] / max_score
        
        print(f"✓ Created predicted success indicators (based on {len(prediction_factors)} factors)")
    
    return df


def display_feature_summary(df):
    """
    Display summary of created features.
    
    Parameters:
    -----------
    df : DataFrame
        DataFrame with engineered features
    """
    print("\n" + "=" * 60)
    print("FEATURE ENGINEERING SUMMARY")
    print("=" * 60)
    
    if df is None:
        print("No data to summarize")
        return
    
    # Categorize features
    original_features = [
        'code_module', 'code_presentation', 'id_student', 'gender', 'region',
        'highest_education', 'imd_band', 'age_band', 'num_of_prev_attempts',
        'studied_credits', 'disability', 'final_result', 'date_registration',
        'date_unregistration', 'module_presentation_length'
    ]
    
    new_features = [col for col in df.columns if col not in original_features]
    
    print(f"\nTotal columns: {len(df.columns)}")
    print(f"New features created: {len(new_features)}")
    
    # Group new features by type
    feature_groups = {
        'Engagement': [f for f in new_features if 'engagement' in f.lower() or 'click' in f.lower()],
        'Performance': [f for f in new_features if 'performance' in f.lower() or 'score' in f.lower() or 'risk' in f.lower()],
        'Temporal': [f for f in new_features if 'timing' in f.lower() or 'date' in f.lower() or 'duration' in f.lower()],
        'Demographic': [f for f in new_features if 'education' in f.lower() or 'age' in f.lower() or 'study' in f.lower() or 'experience' in f.lower() or 'deprivation' in f.lower()],
        'Success': [f for f in new_features if 'success' in f.lower() or 'achievement' in f.lower() or 'completed' in f.lower()]
    }
    
    print("\nNew features by category:")
    for category, features in feature_groups.items():
        if features:
            print(f"\n{category} ({len(features)}):")
            for feat in features:
                print(f"  - {feat}")


# Main execution function
def run(student_profile):
    """
    Run the complete feature engineering pipeline.
    
    Parameters:
    -----------
    student_profile : DataFrame
        Complete student profile dataset
    
    Returns:
    --------
    DataFrame : Profile with all engineered features
    """
    if student_profile is None:
        print("ERROR: student_profile is required")
        return None
    
    # Apply all feature engineering steps
    df = student_profile.copy()
    
    df = create_engagement_features(df)
    df = create_performance_features(df)
    df = create_temporal_features(df)
    df = create_demographic_features(df)
    df = create_success_indicators(df)
    
    # Display summary
    display_feature_summary(df)
    
    print("\n" + "=" * 60)
    print("Feature engineering complete!")
    print("=" * 60)
    print(f"Final dataset: {df.shape[0]:,} rows × {df.shape[1]} columns")
    
    return df


if __name__ == "__main__":
    print("This module requires the student profile dataset to be created first.")
    print("Please run previous preprocessing steps first,")
    print("then pass the student_profile_complete dataset to this module.")

