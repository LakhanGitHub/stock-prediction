import streamlit as st
from PIL import Image

#page settting

st.set_page_config(
    page_title = 'Trading App',
    page_icon = 'chart_with_downwards_trend',
    layout = 'wide'
)

#st.sidebar.title("📉 Analysis & Forecasts")

st.title('Trading Guide App :bar_chart:')
st.markdown('Createdby❤️Lakhan')




st.header('We provide the greatest platform for you to collect all information prior to investing in stock')
#st.image('trading.jpeg') #use_container_width=True
# Open and resize image
#image = Image.open('trading.jpeg')
#image = image.resize((800, 300),Image.LANCZOS)  # Set your desired (width, height)
#st.image(image)
st.markdown('## We provide the following services:')

st.markdown('### :one: Stock Information')
st.write('Throgh this you can see all the informatin about stocks')

st.markdown('### :two: Stock Prediction')
st.write('You can explore predicted closing prices for the next 30 days based on historical stock data and advance forecast modle.')

