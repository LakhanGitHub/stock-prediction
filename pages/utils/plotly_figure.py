import dateutil.relativedelta
import requests
import pandas as pd
import dateutil
import datetime
import plotly.graph_objects as go
import ta
import ta.momentum
import yfinance as yf
import pandas as pd



def get_data(ticker, start_date, end_date):
    """
    Fetch historical stock data using yfinance.
    """
    df = yf.download(ticker, start=start_date, end=end_date, auto_adjust=False)

    if df.empty:
        print(f"No data found for {ticker} between {start_date} and {end_date}")
        return pd.DataFrame()

    # Reset index to make 'date' a column
    df = df.reset_index()
    
    # If multi-level (happens with yfinance), flatten
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = [col[0] if isinstance(col, tuple) else col for col in df.columns]

    # Standardize column names to match your existing code
    df = df.rename(columns={
        "Date": "date",
        "Open": "open",
        "High": "high",
        "Low": "low",
        "Close": "close",
        "Volume": "volume"
    })

    # Ensure correct column order
    df = df[['date', 'open', 'high', 'low', 'close', 'volume']]

    return df



def format_market_cap(market_cap):
    """Formats market cap into Billions (B), Trillions (T), or Millions (M)"""
    if market_cap is None:
        return "N/A"
    trillion = 1_000_000_000_000
    billion = 1_000_000_000
    million = 1_000_000

    if market_cap >= trillion:
        return f"{market_cap / trillion:.2f}T"
    elif market_cap >= billion:
        return f"{market_cap / billion:.2f}B"
    elif market_cap >= million:
        return f"{market_cap / million:.2f}M"
    else:
        return f"{market_cap:,}"  # Show full number for smaller values

#filter data to plot specific period

def get_date_filter(df,num_period):
    df['date'] = pd.to_datetime(df['date'])
    df = df.set_index('date')

    if num_period == '5d':
        date = df.index[-1] - pd.Timedelta(days=5)
    elif num_period == '1m':
        date = df.index[-1] - dateutil.relativedelta.relativedelta(months=1)
    elif num_period == '6m':
        date = df.index[-1] - dateutil.relativedelta.relativedelta(months=6)
    elif num_period == '1y':
        date = df.index[-1] - dateutil.relativedelta.relativedelta(years=1)
    elif num_period == '5y':
        date = df.index[-1] - dateutil.relativedelta.relativedelta(years=5)
    elif num_period == 'ytd':
        date = datetime.datetime(df.index[-1].year,1,1).strftime('%Y-%m-%d')
    else:
        date = df.index[0]
    
    return df.reset_index()[df.reset_index()['date']>date]

def close_chart(df, num_period=False):
    #df = get_date_filter(df,num_period)  
    if num_period:
        df = get_date_filter(df, num_period)
    
    df['date'] = df['date'].dt.strftime('%Y-%m-%d')
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=df['date'], y=df['open'],
                             mode='lines',name='Open',line=dict(width=2, color='#5ab7ff')))
    
    fig.add_trace(go.Scatter(x=df['date'], y=df['close'],
                             mode='lines',name='Close',line=dict(width=2, color='black')))
    
    
    fig.add_trace(go.Scatter(x=df['date'], y=df['high'],
                             mode='lines',name='high',line=dict(width=2, color='#0078ff')))
    
    
    fig.add_trace(go.Scatter(x=df['date'], y=df['low'],
                             mode='lines',name='Low',line=dict(width=2, color='red')))

    fig.update_xaxes(rangeslider_visible=True)
    fig.update_layout(height = 550, margin=dict(l=0, r=20,t=20,b=0), plot_bgcolor = 'white',
                      paper_bgcolor='#0E1117', legend=dict(orientation='h',
                                   yanchor='top',
                                   y=1.12,
                                   xanchor='right', x=1),xaxis=dict(type="category",tickmode="array",tickformat="%Y-%m-%d"))
    return fig


def candelstick(df, num_period):
    df = get_date_filter(df,num_period)
    df['date'] = df['date'].dt.strftime('%Y-%m-%d')
    fig = go.Figure()
    fig.add_trace(go.Candlestick(x=df['date'],
                                 open = df['open'],high=df["high"],
                                 low=df["low"],close=df["close"],increasing_line_color="green",  # candle up
    decreasing_line_color="red",    # candle down
    increasing_fillcolor="green",
    decreasing_fillcolor="red",
    line_width=1 ))
    fig.update_layout(showlegend=False, height=550, margin=dict(l=0,r=20, t=20),plot_bgcolor = 'white',
                      paper_bgcolor="#0E1117",xaxis=dict(type="category"
                                                         ,tickmode="array",tickformat="%Y-%m-%d"))
    return fig


def RSI(df, num_period):
    df = get_date_filter(df,num_period)
    df['date'] = df['date'].dt.strftime('%Y-%m-%d')

    df['RSI'] = ta.momentum.rsi(df['close'], window=14)

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=df['date'], y=df['RSI'],
                             marker_color='orange',name='RSI(14)',line=dict(width=2, color='orange')))
    
    fig.add_trace(go.Scatter(x=df['date'], y=[70]*len(df),
                             marker_color='red',name='Overbrought',line=dict(width=2, color='red', dash='dash')))
    
    fig.add_trace(go.Scatter(x=df['date'], y=[30]*len(df),
                             marker_color='#79da84',name='Oversold',line=dict(width=2, color='#79da84', dash='dash')))

    fig.update_layout(yaxis_range=[0,100],height=200,plot_bgcolor = 'white',
                      paper_bgcolor="#0E1117",margin=dict(l=0, r=20,t=20,b=0),
                       legend=dict(orientation='h',
                                   yanchor='top',
                                   y=1.02,
                                   xanchor='right', x=1),xaxis=dict(type="category"
                                                         ,tickmode="array",tickformat="%Y-%m-%d") )
    return fig


def moving_avg(df, num_period):
    df['SMA_50'] = ta.trend.sma_indicator(df['close'], window=50)
    df = get_date_filter(df,num_period) 
    df['date'] = df['date'].dt.strftime('%Y-%m-%d')
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=df['date'], y=df['open'],
                             mode='lines',name='Open',line=dict(width=2, color='#5ab7ff')))
    
    fig.add_trace(go.Scatter(x=df['date'], y=df['close'],
                             mode='lines',name='Close',line=dict(width=2, color='black')))
    
    
    fig.add_trace(go.Scatter(x=df['date'], y=df['high'],
                             mode='lines',name='high',line=dict(width=2, color='#0078ff')))
    
    
    fig.add_trace(go.Scatter(x=df['date'], y=df['low'],
                             mode='lines',name='Low',line=dict(width=2, color='red')))
    
    fig.add_trace(go.Scatter(x=df['date'], y=df['SMA_50'],
                             mode='lines',name='Low',line=dict(width=2, color='purple')))

    fig.update_xaxes(rangeslider_visible=True)
    fig.update_layout(height = 550, margin=dict(l=0, r=20,t=20,b=0), plot_bgcolor = 'white',
                      paper_bgcolor='#0E1117', legend=dict(orientation='h',
                                   yanchor='top',
                                   y=1.12,
                                   xanchor='right', x=1),xaxis=dict(type="category",tickmode="array",tickformat="%Y-%m-%d"))
    return fig

def MACD(df, num_period):
    #df['date'] = pd.to_datetime(df['date'])
    

    # Calculate MACD using TA library
    df['MACD'] = ta.trend.macd(df['close'], window_slow=26, window_fast=12)
    df['Signal'] = ta.trend.macd_signal(df['close'], window_slow=26, window_fast=12, window_sign=9)
    df['Histogram'] = df['MACD'] - df['Signal']  # Histogram is MACD - Signal

    df = get_date_filter(df,num_period)
    df['date'] = df['date'].dt.strftime('%Y-%m-%d')

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=df['date'], y=df['MACD'],
                             marker_color='orange',name='MACD',line=dict(width=2, color='blue')))
    
    fig.add_trace(go.Scatter(x=df['date'], y=df['Signal'],
                             marker_color='red',name='MACD Signal',line=dict(width=2, color='orange', dash='dash')))
    
    
    fig.update_layout(height=200,plot_bgcolor = 'white',
                      paper_bgcolor='#0E1117',margin=dict(l=0, r=20,t=20,b=0),
                       legend=dict(orientation='h',
                                   yanchor='top',
                                   y=1.40,
                                   xanchor='right', x=1),xaxis=dict(type="category"
                                                         ,tickmode="array",tickformat="%Y-%m-%d") )
    return fig
