import pandas as pd
import sqlite3
import matplotlib.pyplot as plt
import numpy as np

def getTestNames():
    """
    Retrieve the names of all test tables stored in the database.

    Function:
    - Connects to 'CWDatabase.db' and retrieves table names.
    - Filters out non-test tables such as 'StudentRate' and 'SumTest'.
    - Returns only the tables representing formative and mock tests.

    Return:
    - test_tables : list of str
        > A list of table names corresponding to test datasets.
    """

    db = sqlite3.connect('CWDatabase.db')
    cursor = db.cursor()

    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = [row[0] for row in cursor.fetchall()]

    db.close()

    ignore = {"StudentRate", "SumTest"}  # removes these from the test names query
    test_tables = [t for t in tables if t not in ignore]

    #print(test_tables)
    return test_tables


def getStudentResults(id):
    """
    Retrieve all test scores for a given student for every test.

    Function:
    - Retrieves the list of test tables.
    - For each test table:
        > Queries the student's grade using their research ID.
        > Adds the grade to a dictionary if the student attempted the test.
    - Returns a dictionary mapping test names to percentage scores.

    Return:
    - grades : dict
        > { test_name : grade } for all tests the student has completed.
    """

    db = sqlite3.connect('CWDatabase.db')
    cursor = db.cursor()
    grades = {}
    tests = getTestNames()

    for table in tests:
        cursor.execute(f'SELECT Grade FROM "{table}" WHERE "research-id" = ?', (id,))
        result = cursor.fetchone()

        if result:
            grades[table] = result[0]
    
    db.close()
    return grades


def plotStudentResults(grades, id, best_fit = False):
    """
    Plot a student's test performance across all tests.

    Function:
    - Extracts test names and scores from the grades dictionary.
    - Creates a line graph showing the student's performance.
    - Optionally adds a best-fit trend line if best_fit=True.
    - Displays the final plot.

    Return:
    - None
        > Produces a Matplotlib figure but does not return data.
    """

    tests = list(grades.keys())
    scores = list(grades.values())

    plt = setUpGraph(tests,scores, id)
    if best_fit:
        trendLines(plt, tests,scores)

    plt.legend()
    plt.show()


def setUpGraph(tests, scores, id):
    """
    Create and configure the base line graph for student test scores.

    Function:
    - Creates a Matplotlib figure.
    - Plots the student's scores across test names.
    - Adds titles, axis labels, and grid lines.
    - Dynamically adjusts the y-axis limits based on score range.

    Return:
    - plt : Matplotlib.pyplot
        > The configured plot object, ready for additional elements.
    """

    plt.figure(figsize=(8, 5))
    plt.plot(tests, scores, marker='o', linestyle='-', color='b', label='Scores')

    plt.title(f"Student {id}'s Test Scores")
    plt.xlabel('Test')
    plt.ylabel('Grade')
    plt.grid(True)

    min_score = min(scores)
    max_score = max(scores)
    plt.ylim(min_score - 5, max_score + 5)

    return plt


def trendLines(plt, tests, scores):
    """
    Add data labels and a trend line to an existing score plot.

    Function:
    - Places numeric score labels above each plotted point.
    - Computes a linear regression line using numpy.polyfit.
    - Plots the trend line to show overall performance direction.

    Return:
    - None
        > Modifies the existing plot in-place.
    """

    for i, score in enumerate(scores): # add data labels on top of points
        plt.text(i, score+1, str(round(score, 2)), ha='center')

    x = np.arange(len(scores))
    z = np.polyfit(x, scores, 1) # creates trend line by interpolating
    p = np.poly1d(z) # can be used against any data point
    plt.plot(tests, p(x), "r--", label='Trend Line')



### MAIN CODE ##
#
#id = int(input("Enter student ID: "))
#grades = getStudentResults(id)
#
#
#while True:
#    if grades:
#        plotStudentResults(grades,id)
#        # print("Close the graph window to continue.")
#        if input("Do you want to check another student? (y/n): ").lower() == 'y':
#            id = int(input("Enter student ID: "))
#            grades = getStudentResults(id)
#        else:
#            break
#    else:
#        print("There are no results for that student ID.")


