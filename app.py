import streamlit as st
import pandas as pd

# --- Page Configuration ---
st.set_page_config(
    page_title="Sales Forecasting Dashboard",
    layout="wide"
)

# --- Title ---
st.title("AI-Powered Sales Forecasting Dashboard 📈")
st.markdown("This dashboard displays historical sales data, a 12-month forecast, and key business recommendations.")

# --- Data Loading (with caching) ---
@st.cache_data
def load_data():
    try:
        df = pd.read_csv('powerbi_final_dataset.csv')
        df['Order Date'] = pd.to_datetime(df['Order Date'])
        return df
    except FileNotFoundError:
        st.error("Error: 'powerbi_final_dataset.csv' not found. Please ensure the data file is in the same directory.")
        return None

df = load_data()

if df is not None:
    # --- Sidebar Filters ---
    st.sidebar.header("Dashboard Filters")

    region = st.sidebar.multiselect(
        "Select Region:",
        options=df['Region'].unique(),
        default=df['Region'].unique()
    )

    category = st.sidebar.multiselect(
        "Select Category:",
        options=df['Category'].unique(),
        default=df['Category'].unique()
    )

    df_selection = df.query(
        "Region == @region & Category == @category"
    )

    # --- Main Page ---
    st.subheader("Key Metrics")
    total_sales = int(df_selection['Sales'].sum())
    
    # Correctly calculate total forecast by summing the unique monthly forecast values
    forecast_df = df_selection.dropna(subset=['Forecast'])
    if not forecast_df.empty:
        total_forecast = int(forecast_df.groupby(forecast_df['Order Date'].dt.to_period('M'))['Forecast'].first().sum())
    else:
        total_forecast = 0


    col1, col2 = st.columns(2)
    with col1:
        st.metric("Total Historical Sales", f"${total_sales:,}")
    with col2:
        st.metric("Total Forecasted Sales (Next 12 Months)", f"${total_forecast:,}")

    st.markdown("---")

    # --- Main Chart: Actual vs. Forecast ---
    st.subheader("Sales Trend vs. Forecast")

    monthly_sales = df_selection.set_index('Order Date')['Sales'].resample('MS').sum().rename("Actual Sales")
    
    # Handle forecast data correctly for plotting
    forecast_data = df_selection.dropna(subset=['Forecast']).set_index('Order Date')['Forecast'].resample('MS').first().rename("Forecasted Sales")
    
    chart_data = pd.concat([monthly_sales, forecast_data], axis=1)

    st.line_chart(chart_data)

    # --- Business Recommendations ---
    st.subheader("Business Recommendations")
    st.info(
        """
        - **Inventory Planning:** Use the forecast to optimize stock levels, especially for the predicted Q4 peak season.
        - **Marketing Strategy:** Align marketing campaigns with forecasted peaks, focusing on high-performing categories and regions.
        - **Operational Efficiency:** Adjust staffing and resources based on the predicted sales volume to manage costs effectively.
        """
    )

    # --- Raw Data Display ---
    with st.expander("View Detailed Data"):
        st.dataframe(df_selection)