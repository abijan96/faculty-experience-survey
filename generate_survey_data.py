import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta

# Set random seed for reproducibility
np.random.seed(42)
random.seed(42)

# Survey parameters
n_responses = 487  # Realistic response rate of ~40% from 1200 faculty

# Define response mappings
colleges = ['Humanities', 'Natural Sciences', 'Engineering', 'Business', 'Design', 'Law', 'Public Policy']
college_weights = [0.25, 0.20, 0.18, 0.15, 0.08, 0.10, 0.04]

ranks = ['Professor', 'Associate Professor', 'Assistant Professor', 'Instructor/Lecturer',
         'Teaching Professor', 'Research Professor']
rank_weights = [0.20, 0.25, 0.30, 0.10, 0.10, 0.05]

appointment_types = ['Tenure-track', 'Tenured', 'Non-tenure track', 'Adjunct/Part-time']
appointment_weights = [0.25, 0.35, 0.30, 0.10]

years_at_institution = ['0-2 years', '3-5 years', '6-10 years', '11-15 years', '16-20 years', 'More than 20 years']
years_weights = [0.20, 0.18, 0.22, 0.18, 0.12, 0.10]

disciplines = ['STEM', 'Social Sciences', 'Humanities', 'Arts & Performance', 'Business', 'Professional fields']
discipline_weights = [0.32, 0.20, 0.22, 0.08, 0.12, 0.06]

genders = ['Man', 'Woman', 'Non-binary', 'Prefer not to say']
gender_weights = [0.58, 0.38, 0.02, 0.02]

races = ['White', 'Asian', 'Black or African American', 'Hispanic or Latino/a/x',
         'Multiple/Other', 'Prefer not to say']
race_weights = [0.68, 0.15, 0.06, 0.05, 0.04, 0.02]

weekly_hours = ['40-49 hours', '50-59 hours', '60-69 hours', '70+ hours']
hours_weights = [0.15, 0.35, 0.32, 0.18]

# Likert scale responses (1-5)
likert_5 = [1, 2, 3, 4, 5]

# Create base demographics
data = {
    'ResponseID': [f'R{i:04d}' for i in range(1, n_responses + 1)],
    'College': np.random.choice(colleges, n_responses, p=college_weights),
    'Rank': np.random.choice(ranks, n_responses, p=rank_weights),
    'AppointmentType': np.random.choice(appointment_types, n_responses, p=appointment_weights),
    'YearsAtInstitution': np.random.choice(years_at_institution, n_responses, p=years_weights),
    'Discipline': np.random.choice(disciplines, n_responses, p=discipline_weights),
    'Gender': np.random.choice(genders, n_responses, p=gender_weights),
    'Race': np.random.choice(races, n_responses, p=race_weights),
}

df = pd.DataFrame(data)

# Function to generate correlated Likert responses with specific patterns
def generate_satisfaction_scores(df, base_mean=3.6, sd=1.0):
    """Generate satisfaction scores with realistic patterns by demographic groups"""
    scores = np.random.normal(base_mean, sd, len(df))

    # Apply demographic adjustments for realism
    # Women slightly lower satisfaction
    scores = np.where(df['Gender'] == 'Woman', scores - 0.4, scores)
    scores = np.where(df['Gender'] == 'Non-binary', scores - 0.7, scores)

    # Faculty of color lower satisfaction
    scores = np.where(df['Race'] == 'Black or African American', scores - 0.6, scores)
    scores = np.where(df['Race'] == 'Hispanic or Latino/a/x', scores - 0.4, scores)
    scores = np.where(df['Race'] == 'Multiple/Other', scores - 0.5, scores)

    # College effects
    scores = np.where(df['College'] == 'Engineering', scores + 0.5, scores)
    scores = np.where(df['College'] == 'Design', scores - 0.6, scores)
    scores = np.where(df['College'] == 'Natural Sciences', scores - 0.3, scores)

    # Junior faculty slightly less satisfied
    scores = np.where(df['YearsAtInstitution'] == '0-2 years', scores - 0.2, scores)

    # Clip to 1-5 range and round
    scores = np.clip(np.round(scores), 1, 5).astype(int)
    return scores

# Q8: Overall Satisfaction (primary outcome)
df['Q8_OverallSatisfaction'] = generate_satisfaction_scores(df, base_mean=3.6, sd=0.95)

# Q9: Likelihood to Recommend (eNPS) - correlated with satisfaction
enps_base = df['Q8_OverallSatisfaction'] + np.random.normal(0, 0.5, len(df))
enps_base = np.clip(np.round(enps_base), 1, 5).astype(int)
df['Q9_LikelihoodToRecommend'] = enps_base

# Q10: Considered Leaving (inverse correlation with satisfaction)
leaving_prob = 6 - df['Q8_OverallSatisfaction'] + np.random.normal(0, 0.8, len(df))
df['Q10_ConsideredLeaving'] = np.clip(np.round(leaving_prob), 1, 5).astype(int)

# Q11: Reasons for leaving (only if Q10 >= 4)
leaving_reasons = {
    'Q11_Workload': [],
    'Q11_Compensation': [],
    'Q11_ResearchSupport': [],
    'Q11_TeachingSupport': [],
    'Q11_DeptClimate': [],
    'Q11_TenurePromotion': [],
    'Q11_LimitedAdvancement': [],
    'Q11_Geographic': [],
    'Q11_BetterOpportunity': [],
    'Q11_LackRecognition': []
}

for idx, row in df.iterrows():
    if row['Q10_ConsideredLeaving'] >= 4:
        # Select 2-4 reasons randomly, weighted by importance
        n_reasons = np.random.choice([2, 3, 4], p=[0.3, 0.5, 0.2])
        reason_probs = [0.25, 0.22, 0.12, 0.08, 0.15, 0.05, 0.08, 0.06, 0.18, 0.12]
        selected = np.random.choice(10, n_reasons, replace=False, p=np.array(reason_probs)/sum(reason_probs))

        for i, key in enumerate(leaving_reasons.keys()):
            leaving_reasons[key].append(1 if i in selected else 0)
    else:
        for key in leaving_reasons.keys():
            leaving_reasons[key].append(0)

for key, values in leaving_reasons.items():
    df[key] = values

# Q12: Workload Manageable (varies by discipline)
workload = generate_satisfaction_scores(df, base_mean=3.3, sd=1.0)
workload = np.where(df['Discipline'] == 'STEM', workload - 0.5, workload)
workload = np.where(df['Discipline'] == 'Business', workload + 0.4, workload)
df['Q12_WorkloadManageable'] = np.clip(workload, 1, 5).astype(int)

# Q13: Work-Life Balance (correlated with workload)
wlb = df['Q12_WorkloadManageable'] + np.random.normal(0, 0.6, len(df))
wlb = np.where(df['Gender'] == 'Woman', wlb - 0.5, wlb)
df['Q13_WorkLifeBalance'] = np.clip(np.round(wlb), 1, 5).astype(int)

# Q14: Weekly Hours (varies by discipline)
hours_by_discipline = []
for disc in df['Discipline']:
    if disc == 'STEM':
        hours = np.random.choice(weekly_hours, p=[0.08, 0.25, 0.39, 0.28])
    elif disc == 'Business':
        hours = np.random.choice(weekly_hours, p=[0.25, 0.48, 0.20, 0.07])
    elif disc == 'Humanities':
        hours = np.random.choice(weekly_hours, p=[0.12, 0.32, 0.38, 0.18])
    else:
        hours = np.random.choice(weekly_hours, p=hours_weights)
    hours_by_discipline.append(hours)
df['Q14_WeeklyHours'] = hours_by_discipline

# Q15: Service Load Appropriate
service = generate_satisfaction_scores(df, base_mean=3.1, sd=1.0)
service = np.where(df['Gender'] == 'Woman', service - 0.5, service)
service = np.where(df['Race'].isin(['Black or African American', 'Hispanic or Latino/a/x']), service - 0.4, service)
df['Q15_ServiceLoad'] = np.clip(service, 1, 5).astype(int)

# Q16: Teaching Resources
teaching_resources = generate_satisfaction_scores(df, base_mean=3.5, sd=0.9)
teaching_resources = np.where(df['College'] == 'Design', teaching_resources - 0.5, teaching_resources)
df['Q16_TeachingResources'] = np.clip(teaching_resources, 1, 5).astype(int)

# Q17: Classroom/Lab Facilities
facilities = df['Q16_TeachingResources'] + np.random.normal(0, 0.7, len(df))
facilities = np.where(df['Discipline'] == 'STEM', facilities - 0.3, facilities)
df['Q17_Facilities'] = np.clip(np.round(facilities), 1, 5).astype(int)

# Q18: Research Funding
research_funding = generate_satisfaction_scores(df, base_mean=3.4, sd=1.0)
research_funding = np.where(df['Discipline'] == 'STEM', research_funding + 0.3, research_funding)
research_funding = np.where(df['Discipline'] == 'Humanities', research_funding - 0.4, research_funding)
research_funding = np.where(df['College'] == 'Natural Sciences', research_funding - 0.4, research_funding)
df['Q18_ResearchFunding'] = np.clip(research_funding, 1, 5).astype(int)

# Q19: Professional Development
prof_dev = generate_satisfaction_scores(df, base_mean=3.7, sd=0.85)
df['Q19_ProfDevelopment'] = np.clip(prof_dev, 1, 5).astype(int)

# Q20: Mentorship
mentorship = generate_satisfaction_scores(df, base_mean=3.4, sd=1.0)
mentorship = np.where(df['YearsAtInstitution'].isin(['0-2 years', '3-5 years']), mentorship - 0.3, mentorship)
mentorship = np.where(df['Gender'] == 'Woman', mentorship - 0.3, mentorship)
mentorship = np.where(df['Race'].isin(['Black or African American', 'Hispanic or Latino/a/x']), mentorship - 0.5, mentorship)
df['Q20_Mentorship'] = np.clip(mentorship, 1, 5).astype(int)

# Q21: Collaboration Opportunities
collaboration = generate_satisfaction_scores(df, base_mean=3.6, sd=0.9)
df['Q21_Collaboration'] = np.clip(collaboration, 1, 5).astype(int)

# Q22: Compensation Competitiveness
compensation = generate_satisfaction_scores(df, base_mean=3.3, sd=1.0)
compensation = np.where(df['Discipline'] == 'Business', compensation + 0.5, compensation)
compensation = np.where(df['Discipline'] == 'Humanities', compensation - 0.4, compensation)
df['Q22_Compensation'] = np.clip(compensation, 1, 5).astype(int)

# Q23 & Q24: Tenure Clarity and Fairness (only for tenure-track/tenured/NTT full-time)
tenure_eligible = df['AppointmentType'].isin(['Tenure-track', 'Tenured', 'Non-tenure track'])

tenure_clarity = np.full(len(df), np.nan)
tenure_clarity[tenure_eligible] = generate_satisfaction_scores(
    df[tenure_eligible], base_mean=3.5, sd=1.0
)
tenure_clarity = np.where(df['College'] == 'Natural Sciences', tenure_clarity - 0.5, tenure_clarity)
tenure_clarity = np.where(df['College'] == 'Design', tenure_clarity + 0.5, tenure_clarity)
df['Q23_TenureClarity'] = tenure_clarity

tenure_fairness = np.full(len(df), np.nan)
tenure_fairness[tenure_eligible] = generate_satisfaction_scores(
    df[tenure_eligible], base_mean=3.4, sd=1.0
)
tenure_fairness = np.where(df['College'] == 'Natural Sciences', tenure_fairness - 0.6, tenure_fairness)
tenure_fairness = np.where(df['College'] == 'Design', tenure_fairness - 0.4, tenure_fairness)
tenure_fairness = np.where(df['Gender'] == 'Woman', tenure_fairness - 0.3, tenure_fairness)
df['Q24_TenureFairness'] = tenure_fairness

# Q25: Hiring Effectiveness
hiring = generate_satisfaction_scores(df, base_mean=3.5, sd=0.9)
df['Q25_HiringEffectiveness'] = np.clip(hiring, 1, 5).astype(int)

# Q26: Psychological Safety (KEY variable - varies significantly)
psych_safety = generate_satisfaction_scores(df, base_mean=3.5, sd=1.0)
psych_safety = np.where(df['Gender'] == 'Woman', psych_safety - 0.6, psych_safety)
psych_safety = np.where(df['Gender'] == 'Non-binary', psych_safety - 0.9, psych_safety)
psych_safety = np.where(df['Race'] == 'Black or African American', psych_safety - 0.7, psych_safety)
psych_safety = np.where(df['College'] == 'Design', psych_safety - 0.6, psych_safety)
df['Q26_PsychologicalSafety'] = np.clip(psych_safety, 1, 5).astype(int)

# Q27: Sense of Belonging (KEY DEI variable)
belonging = generate_satisfaction_scores(df, base_mean=3.8, sd=1.0)
belonging = np.where(df['Gender'] == 'Woman', belonging - 0.5, belonging)
belonging = np.where(df['Gender'] == 'Non-binary', belonging - 1.2, belonging)
belonging = np.where(df['Race'] == 'Black or African American', belonging - 1.0, belonging)
belonging = np.where(df['Race'] == 'Hispanic or Latino/a/x', belonging - 0.6, belonging)
belonging = np.where(df['Race'] == 'Asian', belonging - 0.3, belonging)
# Intersectional effect (women of color)
women_of_color = (df['Gender'] == 'Woman') & (df['Race'].isin(['Black or African American', 'Hispanic or Latino/a/x', 'Asian']))
belonging = np.where(women_of_color, belonging - 0.3, belonging)  # Additional penalty
df['Q27_Belonging'] = np.clip(belonging, 1, 5).astype(int)

# Q28: Campus Inclusivity
inclusivity = df['Q27_Belonging'] + np.random.normal(0, 0.5, len(df))
df['Q28_Inclusivity'] = np.clip(np.round(inclusivity), 1, 5).astype(int)

# Add timestamp
start_date = datetime(2025, 10, 15)
df['Timestamp'] = [start_date + timedelta(days=random.randint(0, 21),
                                          hours=random.randint(0, 23))
                   for _ in range(n_responses)]

# Add open-ended responses (simulate some responses)
sample_comments = [
    "Need better work-life balance policies",
    "Salary not competitive with peer institutions",
    "Excellent research support and facilities",
    "More mentorship needed for junior faculty",
    "Department climate needs improvement",
    "Great collegial atmosphere",
    "Too much administrative burden",
    "Need more teaching assistants",
    "Promotion criteria should be clearer",
    "Very satisfied overall",
    "",  # Empty responses
]

df['Q29_ImprovementSuggestion'] = [random.choice(sample_comments) if random.random() > 0.3 else ""
                                    for _ in range(n_responses)]
df['Q30_AdditionalComments'] = [random.choice(sample_comments) if random.random() > 0.4 else ""
                                 for _ in range(n_responses)]

# Save to CSV
df.to_csv('dashboard/faculty_survey_data.csv', index=False)
print(f"Generated {n_responses} survey responses")
print(f"\nData shape: {df.shape}")
print(f"\nFirst few rows:")
print(df.head())
print(f"\nSummary statistics for key variables:")
print(df[['Q8_OverallSatisfaction', 'Q9_LikelihoodToRecommend', 'Q27_Belonging', 'Q26_PsychologicalSafety']].describe())
