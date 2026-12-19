import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from datetime import datetime

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="AI Stock Research Assistant",
    page_icon="📈",
    layout="wide"
)

st.title("📈 AI Stock Research Assistant")
st.caption("Professional Financial Research Dashboard")

# ==========================================
# HELPER FUNCTIONS
# ==========================================

def safe_value(value, percentage=False):
    if value is None:
        return "N/A"

    try:
        if pd.isna(value):
            return "N/A"

        if percentage:
            return f"{value * 100:.2f}%"

        return f"{value:,.2f}"

    except (TypeError, ValueError):
        return "N/A"


def money(value):
    if value is None:
        return "N/A"

    try:
        if pd.isna(value):
            return "N/A"

        return f"${value:,.0f}"

    except (TypeError, ValueError):
        return "N/A"


def get_metric(data, key):
    return data.get(key)


def display_statement(statement):
    if statement is not None and not statement.empty:
        st.dataframe(
            statement,
            use_container_width=True
        )
    else:
        st.info("Financial statement unavailable.")


# ==========================================
# SIDEBAR
# ==========================================

st.sidebar.title("Research Settings")

ticker_symbol = st.sidebar.text_input(
    "Stock Ticker",
    value="NVDA"
).strip().upper()

period = st.sidebar.selectbox(
    "Historical Chart Period",
    ["6mo", "1y", "2y", "5y", "10y"],
    index=1
)

st.sidebar.caption(
    "Data provider: Yahoo Finance via yfinance"
)

research_button = st.sidebar.button(
    "🔍 Research Company",
    use_container_width=True
)

# ==========================================
# MAIN RESEARCH ENGINE
# ==========================================

if research_button:

    if not ticker_symbol:
        st.error("Please enter a valid ticker.")
        st.stop()

    with st.spinner("Researching company..."):

        try:

            stock = yf.Ticker(ticker_symbol)

            info = stock.info

            history = stock.history(period=period)

            if history.empty:
                st.error("No historical stock data found.")
                st.stop()

            # ==================================
            # COMPANY PROFILE
            # ==================================

            company_name = info.get(
                "longName",
                ticker_symbol
            )

            st.header(company_name)

            st.write(
                info.get(
                    "longBusinessSummary",
                    "Company description unavailable."
                )
            )

            st.caption(
                f"Ticker: {ticker_symbol} | "
                f"Data retrieved: {datetime.now().strftime('%Y-%m-%d %H:%M')}"
            )

            st.divider()

            # ==================================
            # FINANCIAL OVERVIEW
            # ==================================

            st.header("💰 Financial Overview")

            col1, col2, col3, col4 = st.columns(4)

            with col1:
                st.metric(
                    "Market Capitalization",
                    money(get_metric(info, "marketCap"))
                )

            with col2:
                st.metric(
                    "Revenue",
                    money(get_metric(info, "totalRevenue"))
                )

            with col3:
                st.metric(
                    "Net Income",
                    money(get_metric(info, "netIncomeToCommon"))
                )

            with col4:
                st.metric(
                    "Profit Margin",
                    safe_value(
                        get_metric(info, "profitMargins"),
                        percentage=True
                    )
                )

            # ==================================
            # FINANCIAL HEALTH
            # ==================================

            st.divider()
            st.header("🏦 Financial Health")

            balance_sheet = stock.balance_sheet

            cash = get_metric(info, "totalCash")
            debt = get_metric(info, "totalDebt")
            current_assets = get_metric(
                info,
                "currentAssets"
            )
            current_liabilities = get_metric(
                info,
                "currentLiabilities"
            )

            operating_cash_flow = get_metric(
                info,
                "operatingCashflow"
            )

            free_cash_flow = get_metric(
                info,
                "freeCashflow"
            )

            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric("Total Cash", money(cash))

            with col2:
                st.metric("Total Debt", money(debt))

            with col3:
                if cash is not None and debt is not None:
                    st.metric(
                        "Net Cash",
                        money(cash - debt)
                    )
                else:
                    st.metric("Net Cash", "N/A")

            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric(
                    "Current Assets",
                    money(current_assets)
                )

            with col2:
                st.metric(
                    "Current Liabilities",
                    money(current_liabilities)
                )

            with col3:

                if (
                    current_assets is not None
                    and current_liabilities not in (None, 0)
                ):

                    st.metric(
                        "Current Ratio",
                        f"{current_assets / current_liabilities:.2f}"
                    )

                else:
                    st.metric("Current Ratio", "N/A")

            st.subheader("Cash Flow")

            col1, col2 = st.columns(2)

            with col1:
                st.metric(
                    "Operating Cash Flow",
                    money(operating_cash_flow)
                )

            with col2:
                st.metric(
                    "Free Cash Flow",
                    money(free_cash_flow)
                )

            # ==================================
            # FINANCIAL PERFORMANCE
            # ==================================

            st.divider()
            st.header("📊 Financial Performance")

            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric(
                    "Gross Margin",
                    safe_value(
                        get_metric(info, "grossMargins"),
                        percentage=True
                    )
                )

            with col2:
                st.metric(
                    "Operating Margin",
                    safe_value(
                        get_metric(info, "operatingMargins"),
                        percentage=True
                    )
                )

            with col3:
                st.metric(
                    "Net Margin",
                    safe_value(
                        get_metric(info, "profitMargins"),
                        percentage=True
                    )
                )

            col1, col2 = st.columns(2)

            with col1:
                st.metric(
                    "Revenue Growth",
                    safe_value(
                        get_metric(info, "revenueGrowth"),
                        percentage=True
                    )
                )

            with col2:
                st.metric(
                    "Earnings Growth",
                    safe_value(
                        get_metric(info, "earningsGrowth"),
                        percentage=True
                    )
                )

            # ==================================
            # VALUATION
            # ==================================

            st.divider()
            st.header("💵 Valuation")

            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric(
                    "Trailing P/E",
                    safe_value(
                        get_metric(info, "trailingPE")
                    )
                )

            with col2:
                st.metric(
                    "Forward P/E",
                    safe_value(
                        get_metric(info, "forwardPE")
                    )
                )

            with col3:
                st.metric(
                    "PEG Ratio",
                    safe_value(
                        get_metric(info, "pegRatio")
                    )
                )

            col1, col2 = st.columns(2)

            with col1:
                st.metric(
                    "Price / Sales",
                    safe_value(
                        get_metric(info, "priceToSalesTrailing12Months")
                    )
                )

            with col2:
                st.metric(
                    "Enterprise Value",
                    money(
                        get_metric(info, "enterpriseValue")
                    )
                )

            # ==================================
            # TECHNICAL ANALYSIS
            # ==================================

            st.divider()
            st.header("📈 Technical Analysis")

            history = history.copy()

            history["MA17"] = history["Close"].rolling(17).mean()
            history["MA50"] = history["Close"].rolling(50).mean()
            history["MA200"] = history["Close"].rolling(200).mean()

            delta = history["Close"].diff()

            gain = delta.clip(lower=0)
            loss = -delta.clip(upper=0)

            avg_gain = gain.ewm(
                alpha=1/14,
                min_periods=14,
                adjust=False
            ).mean()

            avg_loss = loss.ewm(
                alpha=1/14,
                min_periods=14,
                adjust=False
            ).mean()

            rs = avg_gain / avg_loss.replace(0, np.nan)

            history["RSI"] = 100 - (100 / (1 + rs))

            history["RSI"] = history["RSI"].mask(
                (avg_loss == 0) & (avg_gain > 0),
                100
            )

            latest = history.iloc[-1]

            col1, col2, col3, col4 = st.columns(4)

            with col1:
                st.metric(
                    "Closing Price",
                    f"${latest['Close']:.2f}"
                )

            with col2:
                st.metric(
                    "MA17",
                    safe_value(latest["MA17"])
                )

            with col3:
                st.metric(
                    "MA50",
                    safe_value(latest["MA50"])
                )

            with col4:
                st.metric(
                    "RSI",
                    safe_value(latest["RSI"])
                )

            fig = go.Figure()

            fig.add_trace(
                go.Scatter(
                    x=history.index,
                    y=history["Close"],
                    name="Closing Price"
                )
            )

            for column in ["MA17", "MA50", "MA200"]:

                fig.add_trace(
                    go.Scatter(
                        x=history.index,
                        y=history[column],
                        name=column
                    )
                )

            fig.update_layout(
                title=f"{ticker_symbol} Technical Analysis",
                xaxis_title="Date",
                yaxis_title="Price",
                hovermode="x unified",
                height=550
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

            st.subheader("Trading Volume")

            volume_fig = go.Figure()

            volume_fig.add_trace(
                go.Bar(
                    x=history.index,
                    y=history["Volume"],
                    name="Volume"
                )
            )

            volume_fig.update_layout(
                height=300
            )

            st.plotly_chart(
                volume_fig,
                use_container_width=True
            )

                       # ==================================
            # FINANCIAL STATEMENTS
            # ==================================

            st.divider()
            st.header("📑 Financial Statements")

            statement_period = st.radio(
                "Reporting Period",
                ["Annual", "Quarterly"],
                horizontal=True
            )

            if statement_period == "Annual":
                income = stock.income_stmt
                balance = stock.balance_sheet
                cashflow = stock.cashflow
            else:
                income = stock.quarterly_income_stmt
                balance = stock.quarterly_balance_sheet
                cashflow = stock.quarterly_cashflow

            tab1, tab2, tab3 = st.tabs([
                "Income Statement",
                "Balance Sheet",
                "Cash Flow"
            ])

            with tab1:
                st.subheader("Income Statement")
                display_statement(income)

            with tab2:
                st.subheader("Balance Sheet")
                display_statement(balance)

            with tab3:
                st.subheader("Cash Flow Statement")
                display_statement(cashflow)

            # ==================================
            # COMPANY INFORMATION
            # ==================================

            st.divider()
            st.header("🏢 Company Information")

            col1, col2, col3 = st.columns(3)

            with col1:
                st.write("**Sector**")
                st.write(info.get("sector", "N/A"))

            with col2:
                st.write("**Industry**")
                st.write(info.get("industry", "N/A"))

            with col3:
                st.write("**Employees**")
                st.write(
                    info.get("fullTimeEmployees", "N/A")
                )

            st.success(
                f"Research completed for {ticker_symbol}!"
            )

            st.caption(
                "Source: Yahoo Finance via yfinance. "
                "Data may be delayed, incomplete or revised. "
                "Verify important figures against company filings."
            )

        except Exception as error:

            st.error(
                f"Research failed: {error}"
            )

            st.exception(error)

else:

    st.info(
        "Enter a stock ticker in the sidebar and click "
        "'Research Company' to begin."
    )

    st.markdown(
        """
        ### Available Research Modules

        - 🏢 Company Profile
        - 💰 Financial Health
        - 📊 Financial Performance
        - 💵 Valuation
        - 📈 Technical Analysis
        - 📑 Financial Statements
        """
    )