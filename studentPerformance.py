import pandas as pd
import sqlite3
import matplotlib.pyplot as plt
import numpy as np
import testResults

def getQuestionScores(test_name, student_id):
    """
    Select all questions in the test for a given student and return the scores attained.

    Function:
    - Queries the database corresponding to the test name.
    - Selects the row for the given Student ID
    - Returns the question columns as a dictionary, mapping question to the scores.
    
    Return:
    - question_scores : dictionary
        > dictionary of {question name: score} for that student
    """ 

    db = sqlite3.connect('CWDatabase.db')
    cursor = db.cursor()

    cursor.execute(f'SELECT * FROM "{test_name}" WHERE "research-id" = ?', (student_id,))
    row = cursor.fetchone()
    columns = [col[0] for col in cursor.description]

    db.close()

    if not row:
        return {}

    data = dict(zip(columns, row))

    # Only include question columns
    question_scores = {k: v for k, v in data.items() if k.startswith("Q")}

    return question_scores


def getQuestionAverages(test_name):
    """
    Calculate the average score for each question in a given test.

    Function:
    - Queries the database table corresponding to the test name.
    - Loads all students who attempted the test.
    - Extracts only the question columns.
    - Computes the mean score for each question across all students.

    Return:
    - question_averages : dictionary
        > dictionary of {question name: average score} for the test
    """

    db = sqlite3.connect('CWDatabase.db')
    cursor = db.cursor()

    cursor.execute(f'SELECT * FROM "{test_name}"')
    rows = cursor.fetchall()
    columns = [col[0] for col in cursor.description]

    db.close()

    df = pd.DataFrame(rows, columns=columns)
    question_cols = [c for c in df.columns if c.startswith("Q")]

    return df[question_cols].mean().to_dict()


def plotQuestionBarChart(test_name, student_id):
    """
    Plot a bar chart showing a student's performance on each question in a test.

    Function:
    - Retrieves the student's question-level scores for the specified test.
    - Retrieves the average score for each question across all students.
    - Plots two bars per question:
        > Absolute Mark: the student's raw score
        > Relative Mark:the student's score minus the question average
    - Displays the chart using Matplotlib.

    Return:
    - None
        > The function produces a visual bar chart and does not return data.
    """

    student_scores = getQuestionScores(test_name, student_id)
    if not student_scores:
        print("No results found for that student in this test.")
        return

    averages = getQuestionAverages(test_name)

    questions = list(student_scores.keys())
    absolute_scores = list(student_scores.values())
    relative_scores = [student_scores[q] - averages[q] for q in questions]

    plt.figure(figsize=(10, 6))
    x = np.arange(len(questions))

    plt.bar(x - 0.2, absolute_scores, width=0.4, label="Absolute Mark", color='skyblue')
    plt.bar(x + 0.2, relative_scores, width=0.4, label="Relative (vs avg)", color='orange')

    plt.xticks(x, questions)
    plt.xlabel("Question")
    plt.ylabel("Score")
    plt.title(f"Student {student_id} – Performance in {test_name}")
    plt.axhline(0, color='black', linewidth=0.8)
    plt.legend()
    plt.grid(axis='y', linestyle='--', alpha=0.5)
    plt.show()


def plotQuestionLineGraph(test_name, student_id):
    """
    Plot a line graph showing a student's performance trend across all questions in a test.

    Function:
    - Retrieves the student's question-level scores for the specified test.
    - Retrieves the average score for each question across all students.
    - Plots two lines:
        * Student Mark: the student's absolute score per question
        * Average Mark: the mean score for each question
    - Displays the trend using Matplotlib.

    Return:
    - None
        > The function produces a visual line graph and does not return data.
    """

    student_scores = getQuestionScores(test_name, student_id)
    if not student_scores:
        print("No results found for that student in this test.")
        return

    averages = getQuestionAverages(test_name)

    questions = list(student_scores.keys())
    absolute_scores = list(student_scores.values())
    average_scores = [averages[q] for q in questions]

    plt.figure(figsize=(10, 6))
    x = np.arange(len(questions))

    # student line
    plt.plot(x, absolute_scores, marker='o', label="Student Mark", color='blue')

    # average line
    plt.plot(x, average_scores, marker='o', label="Average Mark", color='green')
    plt.xticks(x, questions)
    plt.xlabel("Question")
    plt.ylabel("Score")
    plt.title(f"Student {student_id} – Question Trend in {test_name}")
    plt.axhline(0, color='black', linewidth=0.8)
    plt.legend()
    plt.grid(True)
    plt.show()


def getStudentVsAverage(id):
    """
    Retrieve a student's performance across all tests and compare it to the test averages.

    Function:
    - Retrieves the list of all test tables from the database.
    - For each test:
        * Selects the student's grade (if they attempted the test).
        * Computes the average grade for that test across all students.
        * Calculates the student's relative performance (student - average).
    - Collects all results into a structured DataFrame.

    Return:
    - df : pandas.DataFrame
        > A table containing:
            - Test name
            - Student's percentage score
            - Average percentage score
            - Relative score (student minus average)
    """

    db = sqlite3.connect('CWDatabase.db')
    cursor = db.cursor()

    tests = testResults.getTestNames()
    results = []

    for test in tests:
        # Student grade
        cursor.execute(f'SELECT Grade FROM "{test}" WHERE "research-id" = ?', (id,))
        row = cursor.fetchone()
        student_grade = row[0] if row else None

        # Test average
        cursor.execute(f'SELECT AVG(Grade) FROM "{test}"')
        avg_grade = cursor.fetchone()[0]

        if student_grade is not None:
            relative = student_grade - avg_grade
            results.append([test, student_grade, avg_grade, relative])
    db.close()

    df = pd.DataFrame(results, columns=["Test", "Student (%)", "Average (%)", "Relative (%)"])
    return df
