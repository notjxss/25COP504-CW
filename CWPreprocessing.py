import pandas as pd
import sqlite3

def openCSV(name):
    """
    Open a CSV file from the TestResult folder and extract its contents.

    Function:
    - Loads the CSV file located inside the 'TestResult' subfolder.
    - If the file represents a test (its name contains 'Test'):
        * Identifies the grade column (e.g., 'Grade/100').
        * Extracts the maximum possible grade from the column header.
        * Returns both the cleaned CSV and the max grade.
    - If the file is not a test (e.g., StudentRate), the CSV is returned as is.

    Return:
    - csv : pandas.DataFrame
        > The loaded CSV data.
    - max_grade : int (only for test files)
        > The maximum possible grade extracted from the grade column.
    """

    csv = pd.read_csv("TestResult/" + name)

    if "Test" in name: # not needed for student rate
        grade_col = [col for col in csv.columns if col.lower().startswith('grade')][0]
        max_grade = int(grade_col.split('/')[-1])
    else:
        return csv

    return csv, max_grade


def cleanColumns(csv):
    """
    Clean and standardise column names in a test CSV file.

    Function:
    - Strips leading and trailing whitespace from all column names.
    - Removes the '/xxx' suffix from question and grade columns 
        > 'Q1/10' -> 'Q1'
        > 'Grade/100' -> 'Grade'.
    - Replaces spaces with hyphens and removes any remaining '/' characters.
    - Normalises patterns such as 'Q-' → 'Q' and removes '_100' suffixes.
    - Converts all question columns to numeric values.
    - Fills any missing values with 0 to ensure consistency.

    Return:
    - csv : pandas.DataFrame
        > The cleaned DataFrame with standardised column names and numeric question values.
    """

    csv.columns = csv.columns.str.strip() # removes leading/trailing white spaces
    csv.columns = [col.split('/')[0].strip() if col.startswith('Q') or col.startswith('Grade') else col for col in csv.columns] # removes '/' from Q and Grade columns
    csv.columns = csv.columns.str.replace(' ','-').str.replace('/','') # replaces spaces with '-' and removes '/' from other columns
    csv.columns = csv.columns.str.replace('Q-','Q').str.replace('_100', '')

    q_cols = [col for col in csv.columns if col.startswith('Q')] # fixing data types
    for col in q_cols:
        csv[col] = pd.to_numeric(csv[col], errors='coerce')

    csv = csv.fillna(0)
    return csv


def removeRepeats(csv): 
    """
    Remove repeated attempts on a test, keeping only the highest grade.
    
    Function:
    - Sorts the DataFrame by the 'Grade' column in descending order.
    - Drops duplicate entries based on 'research-id'.
    - Keeps the first occurrence, which corresponds to the highest grade.

    Return:
    - csv : pandas.DataFrame
        > DataFrame containing only the best attempt per student.

    """
    csv = csv.sort_values('Grade', ascending=False)   # sorts grade by highest
    csv = csv.drop_duplicates(subset=['research-id'], keep='first') # keeps first (highest) attempt
    return csv


def removeStateTime(csv):
    """
    Remove unnecessary columns from the test CSV.

    Function:
    - Drops the 'State' and 'Time-taken' columns

    Return:
    - csv : pandas.DataFrame
        > DataFrame without the 'State' and 'Time-taken' columns.
    """

    csv = csv.drop(columns=['State', 'Time-taken'])
    return csv


def cleanCSVTests(csv):
    """
    Removes all unnecessary metadata from columns, into one function.

    Function:
    - Cleans and standardises column names.
    - Removes repeated attempts.

    Return:
        - new_csv : pandas.DataFrame
            > Fully cleaned test data.
    """

    new_csv = cleanColumns(csv)
    new_csv = removeRepeats(new_csv)
    new_csv = removeStateTime(new_csv)

    return new_csv


def scaleGrade(csv, max_grade):
    """
    Convert raw grades into a percentage scale.

    Function:
    - Ensures the 'Grade' column is numeric.
    - Returns the percentage of the grade mark.

    Return:
    - csv : pandas.DataFrame
        > DataFrame with the 'Grade' column converted to percentage values.
    """

    csv['Grade'] = pd.to_numeric(csv['Grade'], errors='coerce')
    csv['Grade'] = (csv['Grade'] / max_grade) * 10000
    return csv



def preprocess():
    """
    Loads and cleans all the CSV files, and puts them into the database.

    Function:
    - Opens each formative and summative test CSV.
    - Cleans column names, removes repeated attempts, and drops metadata.
    - Scales grades to percentage format.
    - Loads the processed DataFrames into 'CWDatabase.db', with the following table names:
        > MockTest
        > Test1, Test2, Test3, Test4
        > StudentRate
        > SumTest

    Return:
    - None
        > Writes cleaned data directly into the database.
    """
    
    dfTest_Mock, max_grade = openCSV('Formative_Mock_Test.csv')
    dfCleanTest_Mock = cleanCSVTests(dfTest_Mock)
    dfFormattedCleanTest_Mock = scaleGrade(dfCleanTest_Mock,max_grade)
    
    dfTest_1, max_grade = openCSV('Formative_Test_1.csv')
    dfCleanTest_1 = cleanCSVTests(dfTest_1)
    dfFormattedCleanTest_1 = scaleGrade(dfCleanTest_1,max_grade)
    # print(dfFormattedCleanTest_1.dtypes)
    
    dfTest_2, max_grade = openCSV('Formative_Test_2.csv')
    dfCleanTest_2 = cleanCSVTests(dfTest_2)
    dfFormattedCleanTest_2 = scaleGrade(dfCleanTest_2,max_grade)
    
    dfTest_3, max_grade = openCSV('Formative_Test_3.csv')
    dfCleanTest_3 = cleanCSVTests(dfTest_3)
    dfFormattedCleanTest_3 = scaleGrade(dfCleanTest_3,max_grade)
    
    dfTest_4, max_grade = openCSV('Formative_Test_4.csv')
    dfCleanTest_4 = cleanCSVTests(dfTest_4)
    dfFormattedCleanTest_4 = scaleGrade(dfCleanTest_4,max_grade)
    
    dfStuRate = openCSV('StudentRate.csv')
    
    dfSumTest, max_grade = openCSV('SumTest.csv')
    dfCleanTest_Sum = cleanCSVTests(dfSumTest)
    dfFormattedCleanTest_Sum = scaleGrade(dfCleanTest_Sum,max_grade)
    
    
    ### DATABASE ### 
    # if_exists statement exists because i don't want to delete the file every time i ran this
    
    db = sqlite3.connect("CWDatabase.db")
    dfFormattedCleanTest_Mock.to_sql("MockTest", db, if_exists="replace", index=False)
    dfFormattedCleanTest_1.to_sql("Test1", db, if_exists="replace", index=False)
    dfFormattedCleanTest_2.to_sql("Test2", db, if_exists="replace", index=False)
    dfFormattedCleanTest_3.to_sql("Test3", db, if_exists="replace", index=False)
    dfFormattedCleanTest_4.to_sql("Test4", db, if_exists="replace", index=False)
    dfStuRate.to_sql("StudentRate", db, if_exists="replace", index=False)   
    dfFormattedCleanTest_Sum.to_sql("SumTest", db, if_exists="replace", index=False)    
    db.close()