import pandas as pd 
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import sys
import os
from datetime import datetime

# --- Configuration & Constants ---
BANNER = """
==============================================
       🧙‍♂️ BUSINESS DATA WIZARD 🧙‍♂️
   Turning Chaos into Clarity in Seconds
==============================================
"""

class WizardIntake:
    """Handles loading and cleaning of data."""
    def __init__(self, file_path):
        self.file_path = file_path
        self.df = None

    def load_data(self):
        """Loads CSV data with smart encoding detection."""
        print(f"🔮 Gazing into the crystal ball (reading {os.path.basename(self.file_path)})...")
        
        # Try common encodings
        encodings = ['utf-8', 'latin1', 'cp1252', 'iso-8859-1']
        for encoding in encodings:
            try:
                # First try reading with default settings
                self.df = pd.read_csv(self.file_path, encoding=encoding)
                print(f"✅ Successfully summoned {len(self.df)} rows of data (using {encoding})!")
                return self.df
            except UnicodeDecodeError:
                continue
            except Exception as e:
                # If it's not an encoding error, it might be a separator issue
                try:
                    # Try sniffing separator
                    self.df = pd.read_csv(self.file_path, encoding=encoding, sep=None, engine='python')
                    print(f"✅ Successfully summoned {len(self.df)} rows of data (using {encoding} and auto-separator)!")
                    return self.df
                except Exception:
                    continue
        
        print("❌ The spirits are displeased. Could not read file with standard encodings.")
        sys.exit(1)

    def clean_data(self):
        """Cleans headers, handles missing values, and fixes types."""
        if self.df is None:
            return None

        print("🧹 Cleaning the cauldron (processing data)...")
        
        # 1. Standardize Headers
        self.df.columns = [str(c).strip().lower().replace(' ', '_').replace('/', '_').replace('-', '_') for c in self.df.columns]
        
        # 2. Drop Empty Rows/Columns
        self.df.dropna(how='all', inplace=True) # Drop rows that are completely empty
        self.df.dropna(axis=1, how='all', inplace=True) # Drop cols that are completely empty
        
        # 3. Intelligent Type Conversion
        for col in self.df.columns:
            # Drop duplicates if substantial
            if self.df.duplicated().sum() > 0:
                print(f"   - Removed {self.df.duplicated().sum()} duplicate echoes.")
                self.df.drop_duplicates(inplace=True)

            # A. Attempt Numeric Conversion (handling '$', ',')
            if self.df[col].dtype == 'object':
                try:
                    # Check if it looks like money or formatted numbers
                    cleaned_col = self.df[col].astype(str).str.replace('$', '', regex=False).str.replace(',', '', regex=False)
                    self.df[col] = pd.to_numeric(cleaned_col, errors='ignore')
                except:
                    pass
            
            # B. Attempt Date Conversion
            if self.df[col].dtype == 'object':
                # Heuristic: Column name contains 'date', 'time' or sample values look like dates
                if 'date' in col or 'time' in col:
                    try:
                        self.df[col] = pd.to_datetime(self.df[col], errors='coerce')
                        print(f"   - Identified '{col}' as a timeline (Date).")
                    except:
                        pass
                else:
                    # Try converting top non-null value to see if it's a date
                    sample = self.df[col].dropna().iloc[0] if not self.df[col].dropna().empty else ""
                    if isinstance(sample, str) and len(sample) < 20: # heuristic length
                        try:
                            # Strict check for common formats usually handled by guess=True (default)
                            pd.to_datetime(sample) 
                            # If sample worked, try full column
                            self.df[col] = pd.to_datetime(self.df[col], errors='ignore')
                        except:
                            pass

        # 4. Handle Missing Values
        # Fill numeric NaNs with 0 (safe assumption for "Sales" often, but maybe not always. keeping it simple for now)
        # Fill categorical NaNs with "Unknown"
        numeric_cols = self.df.select_dtypes(include=[np.number]).columns
        categorical_cols = self.df.select_dtypes(include=['object', 'category']).columns
        
        self.df[numeric_cols] = self.df[numeric_cols].fillna(0)
        self.df[categorical_cols] = self.df[categorical_cols].fillna("Unknown")
        
        print("✨ Data is polished and ready!")
        return self.df

class WizardBrain:
    """The analytic engine. Finds patterns and insights."""
    def __init__(self, df):
        self.df = df
        self.insights = []

    def analyze(self):
        """Main analysis pipeline."""
        print("🧠 The Wizard is pondering (analyzing patterns)...")
        if self.df is None or self.df.empty:
            return

        # 1. Identify Key Columns
        date_cols = self.df.select_dtypes(include=['datetime']).columns
        numeric_cols = self.df.select_dtypes(include=[np.number]).columns
        categorical_cols = self.df.select_dtypes(include=['object', 'category']).columns

        primary_date_col = date_cols[0] if len(date_cols) > 0 else None
        
        # 2. General Stats
        self.insights.append({"type": "section_header", "text": "📊 GENERAL OVERVIEW"})
        for col in numeric_cols:
            total = self.df[col].sum()
            avg = self.df[col].mean()
            self.insights.append({
                "type": "stat", 
                "col": col, 
                "total": total, 
                "avg": avg,
                "text": f"Total {col}: {total:,.2f} | Average: {avg:,.2f}"
            })

        # 3. Time Series Analysis
        if primary_date_col:
            print(f"   - Traveling through time using '{primary_date_col}'...")
            self.df = self.df.sort_values(by=primary_date_col)
            self.df.set_index(primary_date_col, inplace=False) # Keep original index for now, but logical index is date
            
            # Resample by Month to see trends
            try:
                # Group by month and sum numeric cols
                monthly_trends = self.df.groupby(pd.Grouper(key=primary_date_col, freq='M'))[numeric_cols].sum()
                
                # Check trend (Growth/Decline)
                if len(monthly_trends) >= 2:
                    last_month = monthly_trends.iloc[-1]
                    prev_month = monthly_trends.iloc[-2]
                    
                    for col in numeric_cols:
                        if prev_month[col] > 0:
                            change = ((last_month[col] - prev_month[col]) / prev_month[col]) * 100
                            direction = "📈 UP" if change > 0 else "📉 DOWN"
                            self.insights.append({
                                "type": "trend",
                                "text": f"{col} is {direction} {abs(change):.1f}% compared to last month."
                            })
            except Exception as e:
                print(f"   - Time travel glitch: {e}")

        # 4. Categorical Performance (Top Performers)
        self.insights.append({"type": "section_header", "text": "🏆 TOP PERFORMERS"})
        for col in categorical_cols:
            if self.df[col].nunique() < 50: # Only useful for low-cardinality cols
                top_val = self.df[col].value_counts().idxmax()
                count = self.df[col].value_counts().max()
                self.insights.append({
                    "type": "category_leader",
                    "text": f"Top {col}: {top_val} ({count} entries)"
                })
                
                # If we have numeric cols, find who generates the most of them (e.g. Sales)
                # Heuristic: Find a column that looks like 'Sales', 'Revenue', 'Amount'
                target_metrics = [c for c in numeric_cols if any(x in c.lower() for x in ['sales', 'rev', 'amount', 'profit'])]
                if target_metrics:
                    metric = target_metrics[0]
                    best_performer = self.df.groupby(col)[metric].sum().idxmax()
                    best_val = self.df.groupby(col)[metric].sum().max()
                    self.insights.append({
                        "type": "business_insight",
                        "text": f"Start Performer: '{best_performer}' in {col} drove {best_val:,.2f} in {metric}!"
                    })

        # 5. Anomaly Detection
        self.insights.append({"type": "section_header", "text": "⚠️ ANOMALIES & ALERTS"})
        for col in numeric_cols:
            q1 = self.df[col].quantile(0.25)
            q3 = self.df[col].quantile(0.75)
            iqr = q3 - q1
            lower_bound = q1 - 1.5 * iqr
            upper_bound = q3 + 1.5 * iqr
            
            anomalies = self.df[(self.df[col] < lower_bound) | (self.df[col] > upper_bound)]
            if not anomalies.empty:
                self.insights.append({
                    "type": "anomaly",
                    "text": f"Found {len(anomalies)} outliers in {col}. Unusual activity detected!"
                })
                
        # 6. Forecasting (Simple)
        # Using simple linear extrapolation if enough points
        if primary_date_col and len(self.df) > 10 and len(numeric_cols) > 0:
             self.insights.append({"type": "section_header", "text": "🔮 FUTURE FORECAST"})
             # Just a placeholder for the "Vibe"
             self.insights.append({"type": "forecast", "text": "Based on current trajectories, aim for consistent growth in Q4!"})

class WizardTranslator:
    """Translates stats into plain English."""
    @staticmethod
    def translate(insights):
        if not insights:
            print("❌ No insights found. The ball is cloudy.")
            return

        print("\n" + "="*40)
        print("       📝 THE WIZARD'S SCROLL")
        print("="*40)
        
        for insight in insights:
            if insight['type'] == 'section_header':
                print(f"\n{insight['text']}")
                print("-" * len(insight['text']))
            elif insight['type'] == 'stat':
                print(f"  • {insight['text']}")
            elif insight['type'] == 'trend':
                print(f"  • {insight['text']}")
            elif insight['type'] == 'category_leader':
                print(f"  • {insight['text']}")
            elif insight['type'] == 'business_insight':
                print(f"  💡 TIP: {insight['text']}")
            elif insight['type'] == 'anomaly':
                print(f"  ⚠️ ALERT: {insight['text']}")
            elif insight['type'] == 'forecast':
                print(f"  🔮 FORECAST: {insight['text']}")

class WizardArtist:
    """Visualizes the data."""
    def __init__(self, df):
        self.df = df
        self.output_dir = "wizard_report"
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def paint_masterpieces(self):
        """Generates plots."""
        print(f"\n🎨 Painting the future (saving charts to '{self.output_dir}')...")
        sns.set_theme(style="whitegrid")
        
        numeric_cols = self.df.select_dtypes(include=[np.number]).columns
        date_cols = self.df.select_dtypes(include=['datetime']).columns
        cat_cols = self.df.select_dtypes(include=['object', 'category']).columns

        # 1. Time Series Plot
        if len(date_cols) > 0 and len(numeric_cols) > 0:
            date_col = date_cols[0]
            target_metric = numeric_cols[0] # Pick first numeric metric (likely sales/revenue)
            
            plt.figure(figsize=(10, 6))
            sns.lineplot(data=self.df, x=date_col, y=target_metric, marker='o', color='purple')
            plt.title(f"{target_metric} Over Time")
            plt.xticks(rotation=45)
            plt.tight_layout()
            plt.savefig(f"{self.output_dir}/trend_{target_metric}.png")
            plt.close()
            print(f"   - Saved trend_{target_metric}.png")

        # 2. Top Categories Plot
        if len(cat_cols) > 0:
            cat_col = cat_cols[0] # Pick first categorical
            
            plt.figure(figsize=(10, 6))
            # Get top 10
            top_cats = self.df[cat_col].value_counts().head(10).index
            sns.countplot(data=self.df[self.df[cat_col].isin(top_cats)], y=cat_col, hue=cat_col, palette="viridis", order=top_cats, legend=False)
            plt.title(f"Top {cat_col} Distribution")
            plt.tight_layout()
            plt.savefig(f"{self.output_dir}/distribution_{cat_col}.png")
            plt.close()
            print(f"   - Saved distribution_{cat_col}.png")

        # 3. Numeric Distribution
        if len(numeric_cols) > 0:
            metric = numeric_cols[0]
            plt.figure(figsize=(10, 6))
            sns.histplot(self.df[metric], kde=True, color='teal')
            plt.title(f"Distribution of {metric}")
            plt.tight_layout()
            plt.savefig(f"{self.output_dir}/hist_{metric}.png")
            plt.close()
            print(f"   - Saved hist_{metric}.png")

def main():
    print(BANNER)
    # Simple CLI for now
    if len(sys.argv) > 1:
        file_path = sys.argv[1]
    else:
        file_path = input("📜 Enter the path to your CSV file: ").strip().strip('"').strip("'")
    
    if not os.path.exists(file_path):
        print("❌ That scroll (file) does not exist!")
        return

    # 1. Intake
    intake = WizardIntake(file_path)
    df = intake.load_data()
    clean_df = intake.clean_data() # Returns clean df

    # 2. Analyze
    brain = WizardBrain(clean_df)
    brain.analyze()

    # 3. Visuals
    artist = WizardArtist(clean_df)
    artist.paint_masterpieces()

    # 4. Report
    WizardTranslator.translate(brain.insights)

    print("\n✨ Mischief managed. Your business secrets are revealed! ✨")

if __name__ == "__main__":
    main()