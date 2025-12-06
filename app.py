"""
Interactive Web Interface for US Energy Consumption Forecast
Streamlit App for Trump 2.0 Scenario Analysis
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os

# Page configuration
st.set_page_config(
    page_title="US Energy Forecast - Trump 2.0",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .stMetric {
        background-color: white;
        padding: 1rem;
        border-radius: 0.5rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    </style>
""", unsafe_allow_html=True)

@st.cache_data
def load_data():
    """Load historical and future prediction data"""
    try:
        if os.path.exists('historical_data.csv') and os.path.exists('future_predictions.csv'):
            historical = pd.read_csv('historical_data.csv', index_col=0)
            future = pd.read_csv('future_predictions.csv', index_col=0)
            return historical, future
        else:
            # Auto-generate data if not found
            with st.spinner("数据文件未找到，正在自动生成数据..."):
                try:
                    import main
                    historical, future, _, _ = main.main()
                    # Save for next time
                    historical.to_csv('historical_data.csv')
                    future.to_csv('future_predictions.csv')
                    st.success("✓ 数据生成成功！")
                    return historical, future
                except Exception as gen_error:
                    st.error(f"自动生成数据失败: {gen_error}")
                    st.info("请手动运行: `python main.py`")
                    return None, None
    except Exception as e:
        st.error(f"加载数据时出错: {e}")
        return None, None

def create_interactive_chart(historical_df, future_df):
    """Create interactive Plotly charts"""
    # Create subplots
    fig = make_subplots(
        rows=2, cols=1,
        subplot_titles=('Fossil Fuel Usage Forecast', 'Renewable Energy Usage Forecast'),
        vertical_spacing=0.12,
        row_heights=[0.5, 0.5]
    )
    
    # Fossil Usage Plot
    fig.add_trace(
        go.Scatter(
            x=historical_df.index,
            y=historical_df['Fossil_Usage'],
            mode='lines+markers',
            name='Historical Fossil Usage',
            line=dict(color='#d62728', width=3),
            marker=dict(size=8),
            hovertemplate='<b>Year:</b> %{x}<br><b>Fossil Usage:</b> %{y:.2f}<extra></extra>'
        ),
        row=1, col=1
    )
    
    fig.add_trace(
        go.Scatter(
            x=future_df.index,
            y=future_df['Fossil_Usage'],
            mode='lines+markers',
            name='Trump 2.0 Forecast',
            line=dict(color='#ff7f0e', width=3, dash='dash'),
            marker=dict(size=10, symbol='diamond'),
            hovertemplate='<b>Year:</b> %{x}<br><b>Predicted Fossil Usage:</b> %{y:.2f}<extra></extra>'
        ),
        row=1, col=1
    )
    
    # Add vertical line at forecast start
    fig.add_vline(
        x=2024, 
        line_dash="dot", 
        line_color="gray",
        annotation_text="Forecast Start",
        row=1, col=1
    )
    
    # Renewable Usage Plot
    fig.add_trace(
        go.Scatter(
            x=historical_df.index,
            y=historical_df['Renewable_Usage'],
            mode='lines+markers',
            name='Historical Renewable Usage',
            line=dict(color='#2ca02c', width=3),
            marker=dict(size=8),
            hovertemplate='<b>Year:</b> %{x}<br><b>Renewable Usage:</b> %{y:.2f}<extra></extra>'
        ),
        row=2, col=1
    )
    
    fig.add_trace(
        go.Scatter(
            x=future_df.index,
            y=future_df['Renewable_Usage'],
            mode='lines+markers',
            name='Trump 2.0 Forecast',
            line=dict(color='#9467bd', width=3, dash='dash'),
            marker=dict(size=10, symbol='diamond'),
            hovertemplate='<b>Year:</b> %{x}<br><b>Predicted Renewable Usage:</b> %{y:.2f}<extra></extra>'
        ),
        row=2, col=1
    )
    
    # Add vertical line at forecast start
    fig.add_vline(
        x=2024, 
        line_dash="dot", 
        line_color="gray",
        annotation_text="Forecast Start",
        row=2, col=1
    )
    
    # Highlight Paradox Zone
    fig.add_vrect(
        x0=2025, x1=2028,
        fillcolor="yellow", opacity=0.2,
        layer="below", line_width=0,
        annotation_text="Paradox Zone: Renewables grow despite lower subsidies",
        annotation_position="top left",
        row=2, col=1
    )
    
    # Update layout
    fig.update_xaxes(title_text="Year", row=2, col=1)
    fig.update_yaxes(title_text="Fossil Fuel Usage", row=1, col=1)
    fig.update_yaxes(title_text="Renewable Energy Usage", row=2, col=1)
    
    fig.update_layout(
        height=800,
        showlegend=True,
        hovermode='x unified',
        title_text="US Energy Consumption Forecast: Trump 2.0 Scenario (2025-2028)",
        title_x=0.5,
        title_font_size=20
    )
    
    return fig

def create_feature_comparison_chart(historical_df, future_df):
    """Create chart comparing key features"""
    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=('Green Subsidy Index', 'Permitting Ease', 
                       'LCOE Advantage', 'Trade Barrier Solar'),
        specs=[[{"secondary_y": False}, {"secondary_y": False}],
               [{"secondary_y": False}, {"secondary_y": False}]]
    )
    
    features = ['Green_Subsidy_Index', 'Permitting_Ease', 'LCOE_Advantage', 'Trade_Barrier_Solar']
    positions = [(1,1), (1,2), (2,1), (2,2)]
    colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728']
    
    for feature, pos, color in zip(features, positions, colors):
        fig.add_trace(
            go.Scatter(
                x=historical_df.index,
                y=historical_df[feature],
                mode='lines+markers',
                name=f'Historical {feature}',
                line=dict(color=color, width=2),
                showlegend=False
            ),
            row=pos[0], col=pos[1]
        )
        
        fig.add_trace(
            go.Scatter(
                x=future_df.index,
                y=future_df[feature],
                mode='lines+markers',
                name=f'Trump 2.0 {feature}',
                line=dict(color=color, width=2, dash='dash'),
                marker=dict(symbol='diamond'),
                showlegend=False
            ),
            row=pos[0], col=pos[1]
        )
        
        fig.add_vline(
            x=2024, 
            line_dash="dot", 
            line_color="gray",
            row=pos[0], col=pos[1]
        )
    
    fig.update_layout(
        height=600,
        title_text="Key Policy & Economic Features: Historical vs Trump 2.0",
        title_x=0.5
    )
    
    return fig

def main():
    """Main Streamlit app"""
    # Header
    st.markdown('<p class="main-header">⚡ US Energy Consumption Forecast</p>', unsafe_allow_html=True)
    st.markdown('<p style="text-align: center; font-size: 1.2rem; color: #666;">Trump 2.0 Scenario Analysis (2025-2028)</p>', unsafe_allow_html=True)
    
    # Load data
    historical_df, future_df = load_data()
    
    if historical_df is None or future_df is None:
        st.error("""
        **Data files not found. Please run the model first:**
        
        ```bash
        python main.py
        ```
        
        This will generate the necessary data files for the web interface.
        """)
        return
    
    # Sidebar
    with st.sidebar:
        st.header("📊 Dashboard Controls")
        st.markdown("---")
        
        st.subheader("Scenario Overview")
        st.info("""
        **Trump 2.0 Assumptions:**
        - Green Subsidy: 4 (down from 9)
        - Permitting Ease: 9 (extreme deregulation)
        - Trade Barrier Solar: 9 (high protectionism)
        - Industrial Reshoring: Rapid growth
        - Oil Price: Lower range (~$50)
        """)
        
        st.markdown("---")
        st.subheader("Key Insights")
        st.success("""
        **The Red State Paradox:**
        Despite lower green subsidies, renewables continue growing due to:
        1. LCOE Advantage (cost competitiveness)
        2. Permitting Ease (faster approvals)
        3. Technology momentum
        """)
    
    # Main content
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "2024 Fossil Usage",
            f"{historical_df.loc[2024, 'Fossil_Usage']:.1f}",
            delta=f"{future_df.loc[2025, 'Fossil_Usage'] - historical_df.loc[2024, 'Fossil_Usage']:.1f} (2025)"
        )
    
    with col2:
        st.metric(
            "2024 Renewable Usage",
            f"{historical_df.loc[2024, 'Renewable_Usage']:.1f}",
            delta=f"{future_df.loc[2025, 'Renewable_Usage'] - historical_df.loc[2024, 'Renewable_Usage']:.1f} (2025)"
        )
    
    with col3:
        avg_fossil_growth = ((future_df.loc[2028, 'Fossil_Usage'] / future_df.loc[2025, 'Fossil_Usage']) ** (1/3) - 1) * 100
        st.metric(
            "Avg Fossil Growth (2025-2028)",
            f"{avg_fossil_growth:.2f}%",
            delta="Annual"
        )
    
    with col4:
        avg_renewable_growth = ((future_df.loc[2028, 'Renewable_Usage'] / future_df.loc[2025, 'Renewable_Usage']) ** (1/3) - 1) * 100
        st.metric(
            "Avg Renewable Growth (2025-2028)",
            f"{avg_renewable_growth:.2f}%",
            delta="Annual"
        )
    
    st.markdown("---")
    
    # Main forecast chart
    st.subheader("📈 Energy Usage Forecast")
    fig_main = create_interactive_chart(historical_df, future_df)
    st.plotly_chart(fig_main, use_container_width=True)
    
    # Detailed predictions table
    st.markdown("---")
    st.subheader("📋 Detailed Predictions (2025-2028)")
    
    # Combine historical and future for display
    display_df = pd.concat([
        historical_df[['Fossil_Usage', 'Renewable_Usage']].tail(5),
        future_df[['Fossil_Usage', 'Renewable_Usage']]
    ])
    
    # Format the table
    display_df_formatted = display_df.copy()
    display_df_formatted['Fossil_Usage'] = display_df_formatted['Fossil_Usage'].apply(lambda x: f"{x:.2f}")
    display_df_formatted['Renewable_Usage'] = display_df_formatted['Renewable_Usage'].apply(lambda x: f"{x:.2f}")
    display_df_formatted.index.name = 'Year'
    
    st.dataframe(display_df_formatted, use_container_width=True)
    
    # Feature comparison
    st.markdown("---")
    st.subheader("🔍 Policy & Economic Features Comparison")
    fig_features = create_feature_comparison_chart(historical_df, future_df)
    st.plotly_chart(fig_features, use_container_width=True)
    
    # Scenario assumptions table
    st.markdown("---")
    st.subheader("⚙️ Trump 2.0 Scenario Assumptions")
    
    assumptions_data = {
        'Feature': ['Green_Subsidy_Index', 'Permitting_Ease', 'Trade_Barrier_Solar', 
                   'Industrial_Reshoring', 'Oil_Price', 'LCOE_Advantage'],
        'Biden (2021-2024)': [9, 3, 8, 'Moderate Growth', 'Variable', 'Improving'],
        'Trump 2.0 (2025-2028)': [4, 9, 9, 'Rapid Growth (8%)', 'Lower (~$50)', 'Continues Improving'],
        'Impact': ['Lower subsidies', 'Extreme deregulation', 'High protectionism', 
                  'Increased baseload demand', 'Supply glut', 'Technology momentum']
    }
    
    assumptions_df = pd.DataFrame(assumptions_data)
    st.dataframe(assumptions_df, use_container_width=True, hide_index=True)
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: #666; padding: 2rem;'>
        <p>Built with XGBoost Regression Model | Data from FRED (Federal Reserve Economic Data)</p>
        <p>Model trained on 2000-2024 data, forecasting 2025-2028 under Trump 2.0 scenario</p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()

