# 🧙‍♂️ Inside the Magic: How `data_wizard.py` Works

Welcome, apprentice! This document explains the spells and incantations (code) that make the **Business Data Wizard** work. We've built this script to be your automated data analyst.

Here is a breakdown of the machinery under the hood.

---

## 1. Setup & Configuration
At the very top of the script, we import the tools we need (libraries):
- **`pandas`**: The heavy lifter. It creates "DataFrames" (think of them as super-powered Excel sheets in memory).
- **`numpy`**: Helps with number crunching.
- **`matplotlib` & `seaborn`**: The artists. They draw the charts.
- **`sys` & `os`**: Tools to talk to your computer's operating system (like finding files).

We also define a `BANNER` string. This is just for style—it prints the cool title when you run the program!

---

## 2. The `WizardIntake` Class (The Gatekeeper)
**Goal:** getting your data into the script safely.

### `__init__`
This is how the class starts. It just remembers the file path you gave it.

### `load_data()`
**"Gazing into the crystal ball..."**
Opening files can be tricky. Some use different "encodings" (languages for computers).
- **What it does:** It tries to open your CSV file using `utf-8` (standard). If that fails, it tries `latin1` and others. It even tries to guess if your file works differently (like using semicolons instead of commas).
- **Why?** So the script doesn't crash just because your Excel saved the CSV in a weird format.

### `clean_data()`
**"Cleaning the cauldron..."**
Raw data is messy. This function scrubs it clean.
1.  **Standardize Headers:** It takes column names like "Sales Amount ($)" and turns them into `sales_amount` (lowercase, no spaces). This makes the code much easier to write later.
2.  **Drop Empty Stuff:** It deletes rows or columns that are completely blank.
3.  **Fix Numbers:** It looks for columns that *should* be numbers but have symbols like "$" or ",". It removes those symbols so `pandas` can do math on them.
4.  **Fix Dates:** It plays detective. It looks for columns with "date" or "time" in the name, or looks at the first few values to see if they look like dates. If they do, it converts them into real datetime objects so we can sort by time later.
5.  **Fill Gaps:** It fills empty number cells with `0` and empty text cells with "Unknown".

---

## 3. The `WizardBrain` Class (The Analyst)
**Goal:** Asking questions of the data.

### `analyze()`
**"The Wizard is pondering..."**
This is where the magic happens.
1.  **Identify Columns:** It sorts columns into "Numbers", "Dates", and "Categories" (text).
2.  **General Stats:** It calculates Totals and Averages for every number column it finds.
3.  **Time Travel (Time Series):**
    - If it found a date column, it sorts the data by time.
    - It groups data by **Month**.
    - It compares the last month to the one before it to tell you if you are **📈 UP** or **📉 DOWN**.
4.  **Top Performers:**
    - It looks at category columns (like "Product Name").
    - It counts which one appears most often.
    - It also tries to find which one drove the most Sales (by looking for columns named "sales", "revenue", etc.).
5.  **Anomaly Detection:**
    - It uses a statistical rule called "IQR" (Interquartile Range).
    - Basically, it says: "Show me anything that is WAY higher or WAY lower than normal." This catches big spikes or weird errors.
6.  **Forecasting:**
    - A simple feature that looks at your data size and gives a general "Forward looking" statement.

---

## 4. The `WizardTranslator` Class (The Speaker)
**Goal:** Turning math into plain English.

### `translate()`
**"The Wizard's Scroll"**
This part takes the raw results from the Brain and prints them nicely.
- instead of showing raw code output like `{'type': 'stat', 'total': 500}`, it prints:
  `• Total Sales: 500.00 | Average: 50.00`
- It organizes everything into sections so it's easy to read.

---

## 5. The `WizardArtist` Class (The Painter)
**Goal:** Drawing pictures.

### `paint_masterpieces()`
**"Painting the future..."**
This is where we use `seaborn` to facilitate data visualizations.
1.  **Setup:** It creates a folder called `wizard_report` so your desktop doesn't get cluttered.
2.  **Trend Plot:** If you have dates and numbers, it draws a Line Chart showing how things changed over time.
3.  **Distribution Plot:** If you have categories (like "Region"), it draws a Bar Chart showing which one is biggest.
4.  **Histogram:** It draws a curve showing how your numbers are spread out (e.g., are most sales low-value or high-value?).

---

## 6. The `main()` Function
This is the conductor of the orchestra.

1.  It asks you for the **File Path**.
2.  It calls **Intake** to load and clean the file.
3.  It calls **Brain** to analyze the clean data.
4.  It calls **Artist** to save charts.
5.  It calls **Translator** to print the report to your screen.

And that's it! It's a pipeline: **Raw File ➡️ Clean Data ➡️ Insights ➡️ Visuals ➡️ You.** 🚀
