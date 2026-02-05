import pandas as pd
import sqlite3
import matplotlib.pyplot as plt
import numpy as np
import testResults

def get_underperforming_students():
    """
    Retrieve all students' summative and formative results and identify their lowest formative score.

    Function:
    - Loads the summative test results from the database.
    - Retrieves all formative test tables (excluding 'SumTest').
    - Merges each formative test's grades into a single DataFrame.
    - Computes each student's lowest formative grade across all tests.
    - Sorts students by their summative performance in ascending order.

    Return:
    - merged : pandas.DataFrame
        > A table containing research-id, summative grade, all formative grades, and the lowest formative grade.
    - formative_tables : list of str
        > Names of the formative test tables included in the analysis.
    """

    db = sqlite3.connect("CWDatabase.db")

    sum_df = pd.read_sql_query('SELECT "research-id", Grade FROM "SumTest"', db)
    sum_df = sum_df.rename(columns={"Grade": "Summative"})

    all_tests = testResults.getTestNames()
    formative_tables = [t for t in all_tests if t != "SumTest"]

    formative_results = {}

    for table in formative_tables:
        df = pd.read_sql_query(f'SELECT "research-id", Grade FROM "{table}"', db)
        df = df.rename(columns={"Grade": table})
        formative_results[table] = df

    db.close()

    merged = sum_df.copy() # merge all formative grades into one DF

    for table, df in formative_results.items():
        merged = merged.merge(df, on="research-id", how="left")

    merged["LowestFormative"] = merged[formative_tables].min(axis=1)
    merged = merged.sort_values("Summative")

    return merged, formative_tables


def plot_underperforming(df, formative_cols, sid):
    """
    Plot a bar chart showing a student's formative test performance with the lowest score highlighted.

    Function:
    - Extracts the row for the specified student ID.
    - Collects the student's scores for all formative tests.
    - Identifies the lowest formative grade and highlights it in red.
    - Plots a bar chart comparing all formative scores for that student.

    Return:
    - None
        > Displays a Matplotlib bar chart but does not return data.
    """

    row = df[df["research-id"] == sid].iloc[0]

    grades = [row[col] for col in formative_cols]
    lowest = row["LowestFormative"]

    colors = ["red" if g == lowest else "blue" for g in grades]

    plt.figure(figsize=(8, 5))
    plt.bar(formative_cols, grades, color=colors)
    plt.title(f"Student {sid} – Formative Performance\nLowest grade highlighted")
    plt.ylabel("Grade (%)")
    plt.ylim(0, 100)
    plt.grid(axis="y", linestyle="--", alpha=0.5)

    plt.show()