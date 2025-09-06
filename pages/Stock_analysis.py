import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import plotly.graph_objects as go
import plotly.express as px
import datetime
import ta
import requests
import numpy as np
from pages.utils.plotly_figure import get_data, format_market_cap,\
      candelstick,close_chart,RSI, get_date_filter,moving_avg,MACD

#df_1 = pd.read_excel('stock.xlsx')


API_KEY = "lADwJGWz16Tp7PYJtdKbGar2ojpu2RVx"  # Replace with your FMP API key
symbol = "ACN"  # Change this to any stock symbol

#page settting

st.set_page_config(
    page_title = 'Stock Analysis',
    page_icon = 'page_with_curl',
    layout = 'wide'
)

#https://site.financialmodelingprep.com/
st.title('Stock Analysis')

col1, col2, col3 = st.columns(3)
today = datetime.date.today()

with col1:
    tickers =st.text_input('Stock Ticker','TSLA')
    
with col2:
    start_date = st.date_input('Choose Start Date', datetime.date(today.year-1, today.month,today.day))

with col3:
    end_date = st.date_input('Choose End Date', datetime.date(today.year, today.month,today.day))


st.subheader(tickers)

API_KEY = "lADwJGWz16Tp7PYJtdKbGar2ojpu2RVx"  # Replace with your FMP API key
ticker = tickers  # Change this to any stock symbol
profile_url = f"https://financialmodelingprep.com/api/v3/profile/{ticker}?apikey={API_KEY}"
profile_response = requests.get(profile_url)

# Fetch Stock Quote (Price, Volume, etc.)
quote_url = f"https://financialmodelingprep.com/api/v3/quote/{ticker}?apikey={API_KEY}"
quote_response = requests.get(quote_url)
#featching other info
key_metrics_url = f"https://financialmodelingprep.com/api/v3/key-metrics/{ticker}?apikey={API_KEY}"
key_metrics_response = requests.get(key_metrics_url)

if profile_response.status_code == 200 and quote_response.status_code == 200 and key_metrics_response.status_code == 200:
    profile_data = profile_response.json()
    quote_data = quote_response.json()
    key_metrics_data = key_metrics_response.json()

    if key_metrics_data and isinstance(key_metrics_data, list) and len(key_metrics_data) > 0:
        key_metrics = key_metrics_data[0]
    
    if profile_data and quote_data and key_metrics:
        st.markdown(f"**Company Name:** <span style='color: green;'>{profile_data[0].get('companyName')}</span>", unsafe_allow_html=True)
        st.markdown(f"**Full Time Employees:** <span style='color: green;'>{profile_data[0].get('fullTimeEmployees')}</span>", unsafe_allow_html=True)
        #st.write('**Copany Name :**',profile_data[0].get("companyName"))
        #st.write('**Full time Employee :**', profile_data[0].get("fullTimeEmployees"))
        st.write('**Site :**',profile_data[0].get("website"))
        st.write('**Description :**',profile_data[0].get("description"))

        mkt_cap = quote_data[0].get("marketCap","N/A")
        mkt_cap_ = format_market_cap(mkt_cap)
        beta = profile_data[0].get("beta")
        pe = quote_data[0].get("pe","N/A")
        eps = quote_data[0].get("eps","N/A")
        currancy = quote_data[0].get("currency", "USD")

        Revpershare = key_metrics.get("revenuePerShare", "N/A")
        Incomepershare = key_metrics.get("netIncomePerShare","N/A")
        debtoquty = key_metrics.get("debtToEquity","N/A")
        roe = key_metrics.get("roe", "N/A")

        col1, col2 = st.columns(2)
        with col1:
            df = pd.DataFrame(index=['Market Cap', 'Beta','EPS','PE Ratio'])
            df[''] = [mkt_cap_, beta, eps, pe]
            st.dataframe(df, use_container_width=True)
        with col2:
            df1 = pd.DataFrame(index=['Revenue Per Share', 'Net Income Per Share','Debt to Equity','ROE'])
            df1[''] = [Revpershare, Incomepershare, debtoquty, roe]
            st.dataframe(df1, use_container_width=True)


        
        #Stock Data:
    else:
        print("No data found.")
else:
    print("Error fetchi")


df = get_data(ticker,start_date,end_date)
#st.dataframe(df_.head(), use_container_width=True)
#st.dataframe(df_.tail(), use_container_width=True)

col1, col2 = st.columns([1,1])
daily_change = df['close'].iloc[-1]-df['close'].iloc[-2]
daily_chage_pct = daily_change/df['close'].iloc[-2]*100
with col1:
    #st.metric('Daily Change', str(round(df['close'].iloc[-1],2)),str(round(daily_change,2)),daily_chagepct)
    st.metric(
    label="Daily Change",
    value=f"{round(df['close'].iloc[-1], 2)}",  
    delta=f"{round(daily_change, 2)} ({round(daily_chage_pct, 2)}%)"
)
#low and high value
with col2:
    low = round(df['low'].iloc[-1],2)
    high = round(df['high'].iloc[-1],2)
    current = round(df['close'].iloc[-1],2)
    low, high, current = float(low), float(high), float(current)
    # Normalize current value position
    position = (current - low) / (high - low)  # Scale between 0 and 1
    position = np.clip(position, 0, 1)  # Ensure it stays in range

    # Streamlit Layout
    st.write('Daily Change Range ')
    st.markdown(
        f"""
        <div style="display: flex; align-items: center; justify-content: space-between; width: 100%;">
            <span style="color: red; font-weight: bold;">L {low}</span>
            <div style="position: relative; flex: 1; height: 10px; background: #ddd; border-radius: 5px; margin: 0 10px;">
                <div style="position: absolute; left: {position * 100}%; top: 0; 
                            transform: translateX(-50%); width: 8px; height: 10px; 
                            background: blue; border-radius: 50%;"></div>
            </div>
            <span style="color: green; font-weight: bold;">H {high}</span>
        </div>
        """,
        unsafe_allow_html=True
    )




last_10_df = df.tail(10).sort_index(ascending=True).round(3)
st.write('##### Historical Data (Last 10 days)')
st.dataframe(last_10_df, use_container_width=True)

#create buttons
c1, c2, c3, c4, c5, c6, c7, c8, c9, c10, c11, c12 = st.columns([1,1,1,1,1,1,1,1,1,1,1,1])
num_period = ''
with c1:
    if st.button('5d'):
        num_period = '5d'
with c2:
    if st.button('1m'):
        num_period = '1m'
with c3:
    if st.button('6m'):
        num_period = '6m'
with c4:
    if st.button('1y'):
        num_period = '1y'
with c5:
    if st.button('5y'):
        num_period = '5y'
with c6:
    if st.button('Max'):
        num_period = 'max'

#chart type

col1, col2, col3 = st.columns([1,1,4])
with col1:
    chart_type = st.selectbox('Chart Type', ('Candel','Line'), label_visibility="collapsed")
with col2:
    if chart_type == 'Candel':
        indicators = st.selectbox('',('RSI','MACD'))
    else:
        indicators = st.selectbox('',('RSI','Moving Avg','MACD'))

#plot chart------------------
#if chart_type == 'Candel':

#df1 = get_date_filter(df,num_period)

if num_period == '':
    #Candle chart
    if chart_type=='Candel' and indicators=='RSI':
        st.plotly_chart(candelstick(df,'1y'),use_container_width=True)
        st.plotly_chart(RSI(df,'1y'),use_container_width=True)

    if chart_type=='Candel' and indicators=='MACD':
        st.plotly_chart(candelstick(df,'1y'),use_container_width=True)
        st.plotly_chart(MACD(df,'1y'),use_container_width=True)
   
    #Line chart
    if chart_type=='Line' and indicators=='RSI':
        st.plotly_chart(close_chart(df,'1y'),use_container_width=True)
        st.plotly_chart(RSI(df,'1y'),use_container_width=True)

    if chart_type=='Line' and indicators=='Moving Avg':
        st.plotly_chart(close_chart(df,'1y'),use_container_width=True)
        st.plotly_chart(moving_avg(df,'1y'),use_container_width=True)

    if chart_type=='Line' and indicators=='MACD':
        st.plotly_chart(close_chart(df,'1y'),use_container_width=True)
        st.plotly_chart(MACD(df,'1y'),use_container_width=True)
else:
    #Candle chart
    if chart_type=='Candel' and indicators=='RSI':
        st.plotly_chart(candelstick(df,num_period),use_container_width=True)
        st.plotly_chart(RSI(df,num_period),use_container_width=True)

    if chart_type=='Candel' and indicators=='MACD':
        st.plotly_chart(candelstick(df,num_period),use_container_width=True)
        st.plotly_chart(MACD(df,num_period),use_container_width=True)


    #line chart
    if chart_type=='Line' and indicators=='RSI':
        st.plotly_chart(close_chart(df,num_period),use_container_width=True)
        st.plotly_chart(RSI(df,num_period),use_container_width=True)

    if chart_type=='Line' and indicators=='Moving Avg':
        st.plotly_chart(close_chart(df,num_period),use_container_width=True)
        st.plotly_chart(moving_avg(df,num_period),use_container_width=True)

    if chart_type=='Line' and indicators=='MACD':
        st.plotly_chart(close_chart(df,num_period),use_container_width=True)
        st.plotly_chart(MACD(df,num_period),use_container_width=True)



