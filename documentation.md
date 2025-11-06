# Open University Learning Analytics Dataset

## Database Schema Documentation

This document describes the structure and content of the Open University Learning Analytics (OULA) dataset files.

---

## 📁 Dataset Files

### 1. courses.csv

Contains the list of all available modules and their presentations.

**Columns:**

- `code_module` - Code name of the module (serves as identifier)
- `code_presentation` - Presentation code consisting of:
  - Year + "B" for presentations starting in February
  - Year + "J" for presentations starting in October
- `module_presentation_length` - Length of the module presentation in days

**Important Notes:**
- B and J presentations may have different structures, so analyze them separately
- For modules CCC, EEE, and GGG, some previous B/J presentations don't exist, requiring cross-analysis

---

### 2. assessments.csv

Information about assessments in module presentations. Each presentation typically has multiple assessments followed by a final exam.

**Columns:**

- `code_module` - Module identifier
- `code_presentation` - Presentation identifier
- `id_assessment` - Unique assessment identifier
- `assessment_type` - Type of assessment:
  - **TMA**: Tutor Marked Assessment
  - **CMA**: Computer Marked Assessment
  - **Exam**: Final Exam
- `date` - Final submission date (days since module start, where 0 = start date)
- `weight` - Assessment weight in %
  - Exams typically have 100% weight
  - Other assessments sum to 100%

**Important Notes:**
- If exam date is missing, it occurs at the end of the last presentation week

---

### 3. vle.csv

Information about Virtual Learning Environment (VLE) materials (HTML pages, PDFs, etc.) available to students.

**Columns:**

- `id_site` - Material identifier
- `code_module` - Module identifier
- `code_presentation` - Presentation identifier
- `activity_type` - Type of learning material/activity
- `week_from` - Week when material becomes available
- `week_to` - Week until material is available

---

### 4. studentInfo.csv

Demographic information about students and their final results.

**Columns:**

- `code_module` - Module identifier
- `code_presentation` - Presentation identifier
- `id_student` - Unique student identifier
- `gender` - Student gender
- `region` - Geographic region where student lived during the course
- `highest_education` - Highest education level on entry:
  - No Formal quals
  - Lower Than A Level
  - A Level or Equivalent
  - HE Qualification
  - Post Graduate Qualification
- `imd_band` - Index of Multiple Deprivation band (socioeconomic indicator, UK-specific)
- `age_band` - Student age range:
  - 0-35
  - 35-55
  - 55<=
- `num_of_prev_attempts` - Number of times student has attempted this module
- `studied_credits` - Total credits currently studying
- `disability` - Whether student declared a disability (Y/N)
- `final_result` - Final course result:
  - Pass
  - Fail
  - Distinction
  - Withdrawn

---

### 5. studentRegistration.csv

Information about when students registered for and unregistered from module presentations.

**Columns:**

- `code_module` - Module identifier
- `code_presentation` - Presentation identifier
- `id_student` - Student identifier
- `date_registration` - Registration date relative to course start (days)
  - Negative values = registered before start (e.g., -30 = 30 days early)
  - Positive values = registered after start
- `date_unregistration` - Unregistration date relative to course start (days)
  - Empty for students who completed the course
  - Filled for students who withdrew

**Important Notes:**
- Students who unregistered have "Withdrawn" as their final_result in studentInfo.csv

---

### 6. studentAssessment.csv

Results of student assessments. Records only submitted assessments.

**Columns:**

- `id_assessment` - Assessment identifier
- `id_student` - Student identifier
- `date_submitted` - Submission date (days since course start)
- `is_banked` - Flag indicating assessment result transferred from previous presentation (0/1)
- `score` - Assessment score (0-100)
  - Score < 40 = Fail
  - Score >= 40 = Pass

**Important Notes:**
- If student doesn't submit, no record exists
- Final exam submissions may be missing if not stored in system

---

### 7. studentVle.csv

Student interactions with VLE materials.

**Columns:**

- `code_module` - Module identifier
- `code_presentation` - Presentation identifier  
- `id_student` - Student identifier
- `id_site` - VLE material identifier
- `date` - Interaction date (days since course start)
- `sum_click` - Number of times student interacted with material on that day

**Important Notes:**
- This is the largest file in the dataset
- Records every click/interaction with learning materials

---

## 🔗 Data Relationships

The dataset is relational with the following key relationships:

```
courses (code_module, code_presentation)
  ├── assessments (id_assessment)
  │     └── studentAssessment (score, date_submitted)
  ├── vle (id_site)
  │     └── studentVle (sum_click, date)
  └── studentInfo (id_student)
        └── studentRegistration (date_registration, date_unregistration)
```

---

## 📊 Dataset Source

Open University Learning Analytics Dataset (OULAD)
- Contains anonymized data from multiple course modules
- Represents real student learning behavior and outcomes
- Useful for educational data mining and learning analytics research