import streamlit as st
import datetime
import plotly.graph_objects as go
from pages.utils.plotly_figure import get_data
import pandas as pd
from pages.utils.model_train import stationary_check, get_rolling_price,get_differencing_oder,\
    fit_model, evaluate_model, scaling, get_forecast,reverse_scaling, prediction_plot
#page settting

st.set_page_config(
    page_title = 'Stock Prediction',
    page_icon = 'page_with_curl',
    layout = 'wide'
)

st.title('Stock Prediction')
col1, col2, col3 = st.columns(3)
with col1:
    ticker = st.text_input('Stock Ticker','TSLA')
    


st.subheader('Predicting next 30 days Close price for :'+ticker)

today = datetime.date.today()
#end_date = datetime.date(start_date.year-1, start_date.month,start_date.day)

start_date = datetime.date(today.year-1, today.month,today.day)

end_date = datetime.date(today.year, today.month,today.day)


#df = pd.read_excel('stock.xlsx')
st.write(start_date,end_date)
df = get_data(ticker,start_date,end_date)
df = df.set_index('date')
close_price = df[['close']]
#st.write(close_price.shape)
#st.dataframe(close_price.head())
#close_price = close_price.set_index('date')
rolling_price = get_rolling_price(close_price)
differencing_oder = get_differencing_oder(rolling_price) #get value of d
scaled_data, scaler = scaling(rolling_price)
rsme = evaluate_model(scaled_data, differencing_oder)

st.write('**Model RSME Score** :', rsme)

forecast = get_forecast(scaled_data, differencing_oder)
forecast['close'] = reverse_scaling(scaler,forecast['close'])

st.write('##### Forecast Data for next 30 Day(s)')
fig_tail = st.dataframe(forecast.sort_index(ascending=True).round(3))

#plot

    
#df['date'] = df.index.dt.strftime('%Y-%m-%d')
    
st.plotly_chart(prediction_plot(close_price, forecast),width="stretch")
