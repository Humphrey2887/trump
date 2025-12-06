"""
US Energy Consumption Forecast Model - Trump 2.0 Scenario
XGBoost Regression Model for Fossil and Renewable Energy Usage
"""

import numpy as np
import pandas as pd
import pandas_datareader.data as web
from datetime import datetime
import xgboost as xgb
from sklearn.metrics import mean_absolute_error, r2_score
import matplotlib.pyplot as plt
import warnings
warnings.filterwarnings('ignore')

# Set style for better plots
try:
    plt.style.use('seaborn-v0_8-darkgrid')
except:
    try:
        plt.style.use('seaborn-darkgrid')
    except:
        plt.style.use('ggplot')

def fetch_fred_data(start_date='2000-01-01', end_date='2024-12-31'):
    """
    Fetch real macroeconomic data from FRED
    """
    print("Fetching data from FRED...")
    
    try:
        # Industrial Reshoring (Manufacturing Construction)
        industrial = web.DataReader('TLMFGCONS', 'fred', start_date, end_date)
        industrial_annual = industrial.resample('A').mean()
        industrial_annual.columns = ['Industrial_Reshoring']
        
        # GDP
        gdp = web.DataReader('GDP', 'fred', start_date, end_date)
        gdp_annual = gdp.resample('A').mean()
        gdp_annual.columns = ['GDP']
        
        # Oil Price (WTI Crude)
        oil = web.DataReader('DCOILWTICO', 'fred', start_date, end_date)
        oil_annual = oil.resample('A').mean()
        oil_annual.columns = ['Oil_Price']
        
        # Combine all data
        df = pd.concat([industrial_annual, gdp_annual, oil_annual], axis=1)
        df.index = df.index.year
        df.index.name = 'Year'
        
        # Fill any NaNs with forward fill then backward fill
        df = df.ffill().bfill()
        
        print("✓ FRED data fetched successfully")
        return df
        
    except Exception as e:
        print(f"Error fetching FRED data: {e}")
        print("Using synthetic data as fallback...")
        # Fallback: Create synthetic data
        years = np.arange(2000, 2025)
        df = pd.DataFrame({
            'Industrial_Reshoring': np.linspace(50, 200, len(years)) + np.random.normal(0, 10, len(years)),
            'GDP': np.linspace(10000, 25000, len(years)) + np.random.normal(0, 500, len(years)),
            'Oil_Price': 30 + 40 * np.sin(np.linspace(0, 4*np.pi, len(years))) + np.random.normal(0, 5, len(years))
        }, index=years)
        df.index.name = 'Year'
        return df


def create_technical_features(df):
    """
    Create logic-based technical features
    """
    years = df.index.values
    
    # LCOE_Advantage: Renewable Cost Competitiveness
    # Linear interpolation: 2010=-200, 2015=-50, 2019=0, 2024=+60
    lcoe_values = []
    for year in years:
        if year < 2010:
            lcoe_values.append(-200)
        elif year <= 2015:
            # Linear interpolation between 2010 and 2015
            lcoe_values.append(-200 + (year - 2010) * ((-50 - (-200)) / (2015 - 2010)))
        elif year <= 2019:
            # Linear interpolation between 2015 and 2019
            lcoe_values.append(-50 + (year - 2015) * ((0 - (-50)) / (2019 - 2015)))
        elif year <= 2024:
            # Linear interpolation between 2019 and 2024
            lcoe_values.append(0 + (year - 2019) * ((60 - 0) / (2024 - 2019)))
        else:
            lcoe_values.append(60)
    
    df['LCOE_Advantage'] = lcoe_values
    
    # Fracking_Efficiency: Logarithmic growth from 2010
    fracking_values = []
    for year in years:
        if year < 2010:
            fracking_values.append(1.0)
        else:
            # Logarithmic growth: 1.0 in 2010 to 3.5 in 2024
            # Using log scale: y = 1 + (3.5-1) * log(x-2009) / log(15)
            growth_factor = 1.0 + 2.5 * np.log(year - 2009) / np.log(15)
            fracking_values.append(growth_factor)
    
    df['Fracking_Efficiency'] = fracking_values
    
    return df


def create_policy_features(df):
    """
    Create policy index features based on administration timeline
    """
    years = df.index.values
    
    green_subsidy = []
    permitting_ease = []
    trade_barrier_solar = []
    
    for year in years:
        # Green_Subsidy_Index
        if 2000 <= year <= 2008:  # Bush
            green_subsidy.append(2)
        elif 2009 <= year <= 2016:  # Obama
            green_subsidy.append(5)
        elif 2017 <= year <= 2020:  # Trump 1.0
            green_subsidy.append(2)
        elif 2021 <= year <= 2024:  # Biden
            green_subsidy.append(9)
        else:
            green_subsidy.append(5)
        
        # Permitting_Ease
        if 2000 <= year <= 2008:  # Bush
            permitting_ease.append(5)
        elif 2009 <= year <= 2016:  # Obama
            permitting_ease.append(5)
        elif 2017 <= year <= 2020:  # Trump 1.0
            permitting_ease.append(8)
        elif 2021 <= year <= 2024:  # Biden
            permitting_ease.append(3)
        else:
            permitting_ease.append(5)
        
        # Trade_Barrier_Solar
        if year < 2018:
            trade_barrier_solar.append(1)
        elif 2018 <= year <= 2020:  # Trade War
            trade_barrier_solar.append(7)
        elif 2021 <= year <= 2024:  # UFLPA/Tariffs
            trade_barrier_solar.append(8)
        else:
            trade_barrier_solar.append(8)
    
    df['Green_Subsidy_Index'] = green_subsidy
    df['Permitting_Ease'] = permitting_ease
    df['Trade_Barrier_Solar'] = trade_barrier_solar
    
    return df


def simulate_target_variables(df):
    """
    Simulate Fossil_Usage and Renewable_Usage based on feature relationships
    """
    # Normalize features for simulation
    industrial_norm = (df['Industrial_Reshoring'] - df['Industrial_Reshoring'].min()) / (df['Industrial_Reshoring'].max() - df['Industrial_Reshoring'].min())
    gdp_norm = (df['GDP'] - df['GDP'].min()) / (df['GDP'].max() - df['GDP'].min())
    oil_norm = (df['Oil_Price'] - df['Oil_Price'].min()) / (df['Oil_Price'].max() - df['Oil_Price'].min())
    lcoe_norm = (df['LCOE_Advantage'] - df['LCOE_Advantage'].min()) / (df['LCOE_Advantage'].max() - df['LCOE_Advantage'].min())
    green_norm = df['Green_Subsidy_Index'] / 10.0
    fracking_norm = (df['Fracking_Efficiency'] - df['Fracking_Efficiency'].min()) / (df['Fracking_Efficiency'].max() - df['Fracking_Efficiency'].min())
    
    # Fossil_Usage: Positively correlated with Industrial_Reshoring and GDP
    # Negatively impacted by high Oil_Price
    # Positively impacted by Fracking_Efficiency
    fossil_base = 1000
    fossil_usage = (fossil_base + 
                    200 * industrial_norm + 
                    150 * gdp_norm - 
                    100 * oil_norm + 
                    120 * fracking_norm +
                    np.random.normal(0, 20, len(df)))
    
    # Renewable_Usage: Strongly correlated with LCOE_Advantage and Green_Subsidy_Index
    # Negatively impacted by Trade_Barrier_Solar
    renewable_base = 200
    trade_penalty = (df['Trade_Barrier_Solar'] / 10.0) * 30
    renewable_usage = (renewable_base + 
                      250 * lcoe_norm + 
                      180 * green_norm - 
                      trade_penalty +
                      np.random.normal(0, 15, len(df)))
    
    # Ensure positive values
    df['Fossil_Usage'] = np.maximum(fossil_usage, 100)
    df['Renewable_Usage'] = np.maximum(renewable_usage, 50)
    
    return df


def train_models(df):
    """
    Train XGBoost models for Fossil_Usage and Renewable_Usage
    """
    # Prepare features
    feature_cols = ['Industrial_Reshoring', 'GDP', 'Oil_Price', 'LCOE_Advantage', 
                    'Fracking_Efficiency', 'Green_Subsidy_Index', 'Permitting_Ease', 
                    'Trade_Barrier_Solar']
    
    X = df[feature_cols].values
    y_fossil = df['Fossil_Usage'].values
    y_renewable = df['Renewable_Usage'].values
    
    # Time-series split: Use 2000-2019 for training, 2020-2024 for validation
    train_end_idx = np.where(df.index == 2019)[0][0] + 1
    
    X_train = X[:train_end_idx]
    X_val = X[train_end_idx:]
    y_fossil_train = y_fossil[:train_end_idx]
    y_fossil_val = y_fossil[train_end_idx:]
    y_renewable_train = y_renewable[:train_end_idx]
    y_renewable_val = y_renewable[train_end_idx:]
    
    # Train Fossil Usage Model
    print("\nTraining Fossil Usage Model...")
    model_fossil = xgb.XGBRegressor(
        n_estimators=100,
        max_depth=5,
        learning_rate=0.1,
        random_state=42
    )
    model_fossil.fit(X_train, y_fossil_train)
    
    fossil_pred_train = model_fossil.predict(X_train)
    fossil_pred_val = model_fossil.predict(X_val)
    
    print(f"Fossil Model - Train MAE: {mean_absolute_error(y_fossil_train, fossil_pred_train):.2f}")
    print(f"Fossil Model - Val MAE: {mean_absolute_error(y_fossil_val, fossil_pred_val):.2f}")
    print(f"Fossil Model - Val R²: {r2_score(y_fossil_val, fossil_pred_val):.3f}")
    
    # Train Renewable Usage Model
    print("\nTraining Renewable Usage Model...")
    model_renewable = xgb.XGBRegressor(
        n_estimators=100,
        max_depth=5,
        learning_rate=0.1,
        random_state=42
    )
    model_renewable.fit(X_train, y_renewable_train)
    
    renewable_pred_train = model_renewable.predict(X_train)
    renewable_pred_val = model_renewable.predict(X_val)
    
    print(f"Renewable Model - Train MAE: {mean_absolute_error(y_renewable_train, renewable_pred_train):.2f}")
    print(f"Renewable Model - Val MAE: {mean_absolute_error(y_renewable_val, renewable_pred_val):.2f}")
    print(f"Renewable Model - Val R²: {r2_score(y_renewable_val, renewable_pred_val):.3f}")
    
    # Feature Importance
    print("\n" + "="*60)
    print("FOSSIL USAGE MODEL - Feature Importance:")
    print("="*60)
    importance_fossil = pd.DataFrame({
        'Feature': feature_cols,
        'Importance': model_fossil.feature_importances_
    }).sort_values('Importance', ascending=False)
    print(importance_fossil.to_string(index=False))
    
    print("\n" + "="*60)
    print("RENEWABLE USAGE MODEL - Feature Importance:")
    print("="*60)
    importance_renewable = pd.DataFrame({
        'Feature': feature_cols,
        'Importance': model_renewable.feature_importances_
    }).sort_values('Importance', ascending=False)
    print(importance_renewable.to_string(index=False))
    
    return model_fossil, model_renewable, feature_cols


def create_trump2_scenario(model_fossil, model_renewable, feature_cols, df):
    """
    Create Trump 2.0 scenario predictions for 2025-2028
    """
    future_years = np.arange(2025, 2029)
    
    # Get last known values for trend continuation
    last_year = 2024
    last_industrial = df.loc[last_year, 'Industrial_Reshoring']
    last_gdp = df.loc[last_year, 'GDP']
    last_lcoe = df.loc[last_year, 'LCOE_Advantage']
    last_fracking = df.loc[last_year, 'Fracking_Efficiency']
    
    # Create future dataframe
    future_data = []
    
    for year in future_years:
        # Industrial_Reshoring: Continues to rise rapidly
        years_ahead = year - last_year
        industrial = last_industrial * (1 + 0.08 * years_ahead)  # 8% growth per year
        
        # GDP: Moderate growth
        gdp = last_gdp * (1 + 0.025 * years_ahead)  # 2.5% growth per year
        
        # Oil_Price: Lower flat range (supply glut)
        oil_price = 50 + np.random.normal(0, 5)  # Lower range around $50
        
        # LCOE_Advantage: Continues trend (technology doesn't stop)
        lcoe = last_lcoe + 10 * years_ahead  # Continues improving
        
        # Fracking_Efficiency: Slight improvement
        fracking = last_fracking + 0.1 * years_ahead
        
        # Policy indices for Trump 2.0
        green_subsidy = 4  # Lower than Biden's 9, but not 0
        permitting_ease = 9  # Extreme deregulation
        trade_barrier_solar = 9  # High protectionism
        
        future_data.append({
            'Year': year,
            'Industrial_Reshoring': industrial,
            'GDP': gdp,
            'Oil_Price': oil_price,
            'LCOE_Advantage': lcoe,
            'Fracking_Efficiency': fracking,
            'Green_Subsidy_Index': green_subsidy,
            'Permitting_Ease': permitting_ease,
            'Trade_Barrier_Solar': trade_barrier_solar
        })
    
    future_df = pd.DataFrame(future_data)
    future_df.set_index('Year', inplace=True)
    
    # Make predictions
    X_future = future_df[feature_cols].values
    future_df['Fossil_Usage'] = model_fossil.predict(X_future)
    future_df['Renewable_Usage'] = model_renewable.predict(X_future)
    
    return future_df


def visualize_results(df, future_df):
    """
    Create visualization of historical vs predicted trends
    """
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 10))
    
    # Fossil Usage Plot
    ax1.plot(df.index, df['Fossil_Usage'], 'o-', linewidth=2, markersize=8, 
             label='Historical', color='#d62728')
    ax1.plot(future_df.index, future_df['Fossil_Usage'], 's--', linewidth=2, 
             markersize=8, label='Trump 2.0 Prediction', color='#ff7f0e')
    ax1.axvline(x=2024, color='gray', linestyle=':', alpha=0.7, label='Forecast Start')
    ax1.set_xlabel('Year', fontsize=12, fontweight='bold')
    ax1.set_ylabel('Fossil Fuel Usage', fontsize=12, fontweight='bold')
    ax1.set_title('Fossil Fuel Usage: Historical vs Trump 2.0 Forecast', 
                  fontsize=14, fontweight='bold')
    ax1.legend(fontsize=11)
    ax1.grid(True, alpha=0.3)
    
    # Renewable Usage Plot
    ax2.plot(df.index, df['Renewable_Usage'], 'o-', linewidth=2, markersize=8, 
             label='Historical', color='#2ca02c')
    ax2.plot(future_df.index, future_df['Renewable_Usage'], 's--', linewidth=2, 
             markersize=8, label='Trump 2.0 Prediction', color='#9467bd')
    ax2.axvline(x=2024, color='gray', linestyle=':', alpha=0.7, label='Forecast Start')
    
    # Highlight the "Paradox" area (2025-2028)
    ax2.axvspan(2025, 2028, alpha=0.2, color='yellow', label='Paradox Zone')
    ax2.text(2026.5, ax2.get_ylim()[1] * 0.9, 
             'Paradox: Renewables grow despite\nlower subsidies (LCOE + Permitting)', 
             ha='center', fontsize=10, bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.7))
    
    ax2.set_xlabel('Year', fontsize=12, fontweight='bold')
    ax2.set_ylabel('Renewable Usage', fontsize=12, fontweight='bold')
    ax2.set_title('Renewable Usage: Historical vs Trump 2.0 Forecast (Red State Paradox)', 
                  fontsize=14, fontweight='bold')
    ax2.legend(fontsize=11)
    ax2.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('energy_forecast.png', dpi=300, bbox_inches='tight')
    print("\n✓ Visualization saved as 'energy_forecast.png'")
    
    return fig


def main():
    """
    Main execution function
    """
    print("="*60)
    print("US Energy Consumption Forecast - Trump 2.0 Scenario")
    print("="*60)
    
    # Step 1: Data Ingestion & Engineering
    print("\n[Step 1] Data Ingestion & Feature Engineering")
    print("-" * 60)
    df = fetch_fred_data()
    df = create_technical_features(df)
    df = create_policy_features(df)
    df = simulate_target_variables(df)
    
    print(f"\n✓ Dataset created: {len(df)} years (2000-2024)")
    print(f"✓ Features: {len(df.columns)} columns")
    
    # Step 2: Model Training
    print("\n[Step 2] Model Training")
    print("-" * 60)
    model_fossil, model_renewable, feature_cols = train_models(df)
    
    # Step 3: Trump 2.0 Scenario Prediction
    print("\n[Step 3] Trump 2.0 Scenario Prediction (2025-2028)")
    print("-" * 60)
    future_df = create_trump2_scenario(model_fossil, model_renewable, feature_cols, df)
    
    print("\nFuture Predictions:")
    print(future_df[['Fossil_Usage', 'Renewable_Usage']].round(2))
    
    # Step 4: Visualization
    print("\n[Step 4] Visualization")
    print("-" * 60)
    visualize_results(df, future_df)
    
    # Save data for web app
    df.to_csv('historical_data.csv')
    future_df.to_csv('future_predictions.csv')
    print("\n✓ Data saved for web interface")
    
    print("\n" + "="*60)
    print("Analysis Complete!")
    print("="*60)
    
    return df, future_df, model_fossil, model_renewable


if __name__ == "__main__":
    df, future_df, model_fossil, model_renewable = main()

