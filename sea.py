import streamlit as st
import pandas as pd
import numpy as np
import uuid
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import datetime
import io

# --- Configuration ---
CATEGORIES = ['Food', 'Rent', 'Tuition/Fees', 'Books', 'Transport', 'Entertainment', 'Utilities', 'Other']

# --- Data Loading and Persistence ---

def load_data():
    """Loads expense data from session state CSV content or creates a new DataFrame."""
    if 'csv_content' not in st.session_state or not st.session_state.csv_content:
        # Create an empty DataFrame structure
        empty_df = pd.DataFrame(columns=['id', 'date', 'category', 'description', 'amount'])
        # Save the structure as initial CSV content
        st.session_state.csv_content = empty_df.to_csv(index=False)
        return empty_df
    
    # Read CSV content from session state using StringIO
    csv_file = io.StringIO(st.session_state.csv_content)
    df = pd.read_csv(csv_file)
    df['date'] = pd.to_datetime(df['date'])
    
    # Sort by date
    df = df.sort_values(by='date', ascending=True).reset_index(drop=True)
    return df

def save_data(df):
    """Saves the current DataFrame back to the CSV content in session state."""
    st.session_state.csv_content = df.to_csv(index=False)
    
# --- Data Science Core Logic ---

def calculate_ds_insights(df):
    """Performs IQR for Anomaly Detection and Time Series Forecasting."""
    if df.empty or len(df) < 5:
        return None, None, None

    amounts = df['amount'].values
    
    # 1. IQR for Anomaly Detection
    Q1 = np.percentile(amounts, 25)
    Q3 = np.percentile(amounts, 75)
    IQR = Q3 - Q1
    
    # Define Anomaly Boundaries
    LB = Q1 - 1.5 * IQR
    UB = Q3 + 1.5 * IQR
    
    anomalies_df = df[df['amount'] > UB]
    
    # 2. Time Series Forecasting
    df_sorted = df.sort_values(by='date')
    start_date = df_sorted['date'].min()
    end_date = df_sorted['date'].max()
    
    total_days = (end_date - start_date).days
    if total_days <= 0:
        total_days = 1

    grand_total = df['amount'].sum()
    avg_daily_spend = grand_total / total_days
    predicted_next_30_days = avg_daily_spend * 30

    insights = {
        'grand_total': grand_total,
        'avg_daily_spend': avg_daily_spend,
        'predicted_next_30_days': predicted_next_30_days,
        'Q1': Q1,
        'Q3': Q3,
        'IQR': IQR,
        'LB': LB,
        'UB': UB,
        'anomaly_count': len(anomalies_df)
    }

    # 3. Category Distribution
    distribution = df.groupby('category')['amount'].sum().sort_values(ascending=False)
    
    return insights, anomalies_df, distribution

# --- Extended Visualization ---

def set_plot_style(fig, ax):
    """Helper to apply the dark theme style to plots."""
    fig.patch.set_facecolor('#0E1117')
    ax.set_facecolor('#0E1117')
    ax.tick_params(colors='#94A3B8')
    ax.xaxis.label.set_color('#94A3B8')
    ax.yaxis.label.set_color('#94A3B8')
    for spine in ax.spines.values():
        spine.set_edgecolor('#444')

def plot_bar_chart(distribution):
    """Generates a bar chart for expense distribution."""
    fig, ax = plt.subplots(figsize=(10, 5))
    colors = plt.cm.viridis(np.linspace(0, 1, len(distribution)))
    distribution.plot(kind='bar', ax=ax, color=colors)
    
    ax.set_title('Expense Distribution by Category', fontsize=16, color='#F0F2F6')
    ax.set_ylabel('Total Amount (₹)', fontsize=12)
    set_plot_style(fig, ax)
    plt.close(fig) 
    return fig

def plot_pie_chart(distribution):
    """Generates a pie chart for expense composition."""
    fig, ax = plt.subplots(figsize=(8, 8))
    colors = plt.cm.viridis(np.linspace(0, 1, len(distribution)))
    
    wedges, texts, autotexts = ax.pie(
        distribution, 
        labels=distribution.index, 
        autopct='%1.1f%%', 
        startangle=140, 
        colors=colors,
        textprops={'color': '#F0F2F6'}
    )
    
    ax.set_title('Expense Composition', fontsize=16, color='#F0F2F6')
    fig.patch.set_facecolor('#0E1117')
    plt.close(fig)
    return fig

def plot_time_series(df):
    """Generates a time-series line chart of daily spending."""
    # Group by date and sum
    daily_spend = df.groupby('date')['amount'].sum()
    
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(daily_spend.index, daily_spend.values, marker='o', linestyle='-', color='#4DD0E1', linewidth=2)
    
    ax.set_title('Daily Spending Trend', fontsize=16, color='#F0F2F6')
    ax.set_ylabel('Amount (₹)', fontsize=12)
    ax.set_xlabel('Date', fontsize=12)
    
    # Format date axis
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%b %d'))
    plt.xticks(rotation=45)
    
    set_plot_style(fig, ax)
    plt.grid(True, color='#333', linestyle='--', alpha=0.5)
    plt.close(fig)
    return fig

def plot_boxplot(df, insights):
    """Generates a box plot to visualize spread and outliers."""
    fig, ax = plt.subplots(figsize=(10, 5))
    
    # Create boxplot
    box = ax.boxplot(df['amount'], vert=False, patch_artist=True, 
                     boxprops=dict(facecolor='#4DD0E1', color='#4DD0E1'),
                     capprops=dict(color='#F0F2F6'),
                     whiskerprops=dict(color='#F0F2F6'),
                     flierprops=dict(markeredgecolor='#FF4B4B', marker='o'), # Outliers in Red
                     medianprops=dict(color='white'))
    
    # Annotate Thresholds
    ax.axvline(x=insights['UB'], color='#FF4B4B', linestyle='--', alpha=0.7, label=f'Upper Bound (₹{insights["UB"]:.0f})')
    
    ax.set_title('Expense Spread & Outliers (Box Plot)', fontsize=16, color='#F0F2F6')
    ax.set_xlabel('Amount (₹)', fontsize=12)
    ax.legend(facecolor='#0E1117', labelcolor='#94A3B8')
    
    # Remove y-ticks as they aren't needed for single variable
    ax.set_yticks([])
    
    set_plot_style(fig, ax)
    plt.close(fig)
    return fig

# --- Application Layout ---

def app():
    st.set_page_config(layout="wide", page_title="Student DS Analyzer")

    st.title("💰 Student Expense Analyzer")
    st.markdown("<p style='color: #94a3b8;'>Data-driven financial tracker with Advanced Visualizations</p>", unsafe_allow_html=True)

    if 'expenses_df' not in st.session_state:
        st.session_state.expenses_df = load_data()

    # --- Sidebar ---
    with st.sidebar:
        st.header("➕ Log New Data")
        with st.form("new_expense_form"):
            date = st.date_input("Date", datetime.date.today())
            amount = st.number_input("Amount (₹)", min_value=0.01, format="%.2f")
            category = st.selectbox("Category", CATEGORIES)
            description = st.text_input("Description")
            
            if st.form_submit_button("Submit"):
                if amount and description:
                    new_expense = pd.DataFrame([{
                        'id': str(uuid.uuid4()),
                        'date': pd.to_datetime(date),
                        'category': category,
                        'description': description,
                        'amount': amount
                    }])
                    st.session_state.expenses_df = pd.concat([st.session_state.expenses_df, new_expense], ignore_index=True)
                    save_data(st.session_state.expenses_df)
                    st.rerun()

    df = st.session_state.expenses_df.copy()
    insights, anomalies_df, distribution = calculate_ds_insights(df)

    if insights:
        st.header("📊 Data Science Insights")
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Data Points", len(df))
        col2.metric("Avg Daily", f"₹{insights['avg_daily_spend']:.2f}")
        col3.metric("30-Day Forecast", f"₹{insights['predicted_next_30_days']:.0f}")
        col4.metric("Anomalies", f"{insights['anomaly_count']}")
        
        st.divider()

        # --- TABS FOR VISUALIZATION ---
        tab1, tab2, tab3, tab4 = st.tabs(["📊 Bar Chart", "📈 Trend Line", "🥧 Pie Chart", "📦 Box Plot (Outliers)"])
        
        with tab1:
            st.pyplot(plot_bar_chart(distribution))
            
        with tab2:
            st.pyplot(plot_time_series(df))
            st.caption("Shows total daily spending over time. Spikes indicate high-expense days.")
            
        with tab3:
            col_pie, col_legend = st.columns([2, 1])
            with col_pie:
                st.pyplot(plot_pie_chart(distribution))
            with col_legend:
                st.markdown("### Breakdown")
                st.dataframe(distribution, height=300)

        with tab4:
            st.pyplot(plot_boxplot(df, insights))
            st.caption(f"Visualizes the spread of your data. Dots past the Red Dashed Line (₹{insights['UB']:.2f}) are statistical outliers.")
            if insights['anomaly_count'] > 0:
                st.error(f"⚠ {insights['anomaly_count']} outliers detected.")

    st.header("📋 Expense History")
    if not df.empty:
        # Display table (latest first)
        display_df = df.sort_values(by='date', ascending=False)
        st.dataframe(display_df[['date', 'category', 'description', 'amount']], use_container_width=True)

        st.subheader("Delete Entry")
        to_delete = st.selectbox("Select entry:", df['id'].tolist(), 
                                format_func=lambda x: f"{df[df['id'] == x]['description'].iloc[0]} (₹{df[df['id'] == x]['amount'].iloc[0]})")
        if st.button("Delete", type="primary"):
            st.session_state.expenses_df = st.session_state.expenses_df[st.session_state.expenses_df['id'] != to_delete]
            save_data(st.session_state.expenses_df)
            st.rerun()

# --- Entry Point ---
if __name__ == '__main__':
    app()