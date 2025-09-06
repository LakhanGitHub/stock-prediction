from statsmodels.tsa.arima.model import ARIMA
from statsmodels.tsa.stattools import adfuller
import requests
from datetime import datetime,timedelta
from sklearn.metrics import mean_squared_error
import pandas as pd
from sklearn.preprocessing import StandardScaler
import numpy as np
import plotly.graph_objects as go
import warnings
warnings.filterwarnings("ignore", category=UserWarning)

#stationaary check
def stationary_check(close_price):
    adf_test = adfuller(close_price)
    p_val = round(adf_test[1],3)
    return p_val

def get_rolling_price(close_price):
    rolling_price = close_price.close.rolling(window=7).mean().dropna()
    return rolling_price

def get_differencing_oder(close_price):

    p_val = stationary_check(close_price)
    d = 0
    while True:
        if p_val>0.05:
            d=1
            close_price = close_price.diff().dropna()
            p_val = stationary_check(close_price)
        else:
            break
    return d

def fit_model(data,differencing_order):
    model = ARIMA(data, order=(30,differencing_order,30))
    model_fit = model.fit()
    forecast_steps=30
    #pridict
    forecast = model_fit.get_forecast(steps=forecast_steps)
    predictions = forecast.predicted_mean
    
    return predictions

def evaluate_model(orignal_price,differencing_order):
    train_data, test_data = orignal_price[:-30],orignal_price[-30:]
    predictions = fit_model(train_data,differencing_order)
    rsme = mean_squared_error(test_data,predictions)
    return round(rsme,2)

def scaling(close_price):
    scaler = StandardScaler()
    scale_data = scaler.fit_transform(np.array(close_price).reshape(-1,1))
    return scale_data, scaler

def get_forecast(orignal_price,differencing_order):
    predictions = fit_model(orignal_price,differencing_order)
    start_date = datetime.now().strftime('%Y-%m-%d')
    end_date = (datetime.now()+timedelta(days=29)).strftime('%Y-%m-%d')
    forecast_index = pd.date_range(start_date,end_date, freq='D')
    forecast_df = pd.DataFrame(predictions, index=forecast_index,columns=['close'])
    return forecast_df

def reverse_scaling(scaler, scaled_data):
    close_price = scaler.inverse_transform(np.array(scaled_data).reshape(-1,1))
    return close_price




def prediction_plot(close_price, forecast):
    fig = go.Figure()

    # Plot Close Prices
    fig.add_trace(go.Scatter(
        x=close_price.index, y=close_price['close'],
        mode='lines', name='Close Price',
        line=dict(width=2, color="#2084d1")
    ))

    # Plot Forecasted Prices
    fig.add_trace(go.Scatter(
        x=forecast.index, y=forecast['close'],
        mode='lines', name='Future Close Price',
        line=dict(width=2, color='orange')  # Fixed color name
    ))

    # Enable Range Slider
    fig.update_xaxes(rangeslider_visible=True)

    # Update Layout
    fig.update_layout(
        height=550,
        margin=dict(l=0, r=20, t=20, b=0),
        plot_bgcolor='white',
        paper_bgcolor="#0D1017",
        legend=dict(
            orientation='h',
            yanchor='top',
            y=1.12,
            xanchor='right',
            x=1
        ),
        xaxis=dict(
            tickmode="array",
            tickformat="%Y-%m-%d"
        )
    )

    return fig

