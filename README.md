# US Energy Consumption Forecast - Trump 2.0 Scenario

XGBoost regression model to forecast US Energy Consumption under the "Trump 2.0" political scenario (2025-2028).

## Features

- **Data Ingestion**: Fetches real macroeconomic data from FRED (Federal Reserve Economic Data)
- **Feature Engineering**: Creates technical and policy-based features
- **Model Training**: Two XGBoost models for Fossil and Renewable energy usage
- **Scenario Prediction**: Forecasts 2025-2028 based on Trump 2.0 policy assumptions
- **Interactive Web Interface**: Streamlit dashboard with predictions and visualizations

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Step 1: Train the Model

Run the main script to train models and generate predictions:

```bash
python main.py
```

This will:
- Fetch data from FRED (or use synthetic data as fallback)
- Create features and train XGBoost models
- Generate predictions for 2025-2028
- Save data files for the web interface

### Step 2: Launch Web Interface

Start the interactive Streamlit app:

```bash
streamlit run app.py
```

The web interface will open in your browser, showing:
- Interactive charts with historical vs predicted trends
- Detailed prediction tables
- Policy feature comparisons
- Scenario assumptions

## Windows Quick Start

Double-click `run_app.bat` to automatically:
1. Install dependencies
2. Train the model
3. Launch the web interface

## Model Features

### Real Data (from FRED)
- `Industrial_Reshoring`: Manufacturing construction spending
- `GDP`: Gross Domestic Product
- `Oil_Price`: WTI Crude Oil Price

### Technical Features
- `LCOE_Advantage`: Renewable cost competitiveness
- `Fracking_Efficiency`: Technology gains in oil extraction

### Policy Features
- `Green_Subsidy_Index`: Government support for renewables (1-10)
- `Permitting_Ease`: Regulatory ease for energy projects (1-10)
- `Trade_Barrier_Solar`: Trade restrictions on solar (1-10)

## Trump 2.0 Scenario Assumptions

- **Green_Subsidy_Index**: 4 (down from Biden's 9)
- **Permitting_Ease**: 9 (extreme deregulation)
- **Trade_Barrier_Solar**: 9 (high protectionism)
- **Industrial_Reshoring**: Rapid growth (8% annually)
- **Oil_Price**: Lower range (~$50)
- **LCOE_Advantage**: Continues improving (technology momentum)

## The "Red State Paradox"

Despite lower green subsidies, renewables continue growing due to:
1. **LCOE Advantage**: Cost competitiveness makes renewables economically attractive
2. **Permitting Ease**: Faster approvals for utility-scale projects
3. **Technology Momentum**: Continued cost reductions regardless of policy

## Output Files

- `historical_data.csv`: Historical data (2000-2024)
- `future_predictions.csv`: Predictions (2025-2028)
- `energy_forecast.png`: Static visualization

## Requirements

See `requirements.txt` for full list of dependencies.

## Online Deployment (Interactive Web Interface)

### Streamlit Cloud (Recommended)

To deploy the interactive web interface online:

1. **Push this repository to GitHub** (if not already done)
2. **Go to [Streamlit Cloud](https://streamlit.io/cloud)**
3. **Sign in with your GitHub account**
4. **Click "New app"**
5. **Select your repository**: `Humphrey2887/trump`
6. **Main file path**: `app.py`
7. **Python version**: 3.9 or higher
8. **Click "Deploy"**

The app will be available at: `https://your-app-name.streamlit.app`

### Local Deployment

For local use, run:
```bash
python -m streamlit run app.py
```

Then open http://localhost:8501 in your browser.

## Project Structure

```
.
├── main.py              # Core model training and prediction
├── app.py               # Streamlit web interface
├── requirements.txt     # Python dependencies
├── .gitignore          # Git ignore rules
├── .streamlit/         # Streamlit configuration
│   └── config.toml
└── README.md           # This file
```

## License

This project is for educational and research purposes.

