"""
Binance data fetcher for historical OHLCV data
"""

import requests
import pandas as pd
from datetime import datetime, timedelta
import time


class BinanceDataFetcher:
    """Fetch historical OHLCV data from Binance API"""
    
    BASE_URL = "https://api.binance.com/api/v3"
    
    # Timeframe to milliseconds mapping
    TIMEFRAME_MS = {
        '1m': 60 * 1000,
        '5m': 5 * 60 * 1000,
        '15m': 15 * 60 * 1000,
        '1h': 60 * 60 * 1000,
        '4h': 4 * 60 * 60 * 1000,
        '1d': 24 * 60 * 60 * 1000,
    }
    
    @classmethod
    def fetch_historical_data(
        cls,
        symbol: str,
        timeframe: str = '15m',
        days: int = 365,
    ) -> pd.DataFrame:
        """
        Fetch historical OHLCV data from Binance
        
        Args:
            symbol: Trading pair (e.g., 'BTCUSDT')
            timeframe: Candle timeframe ('1m', '5m', '15m', '1h', '4h', '1d')
            days: Number of days of history to fetch
        
        Returns:
            DataFrame with OHLCV data
        """
        
        end_time = datetime.utcnow()
        start_time = end_time - timedelta(days=days)
        
        all_data = []
        current_time = int(start_time.timestamp() * 1000)
        end_time_ms = int(end_time.timestamp() * 1000)
        
        print(f"Fetching {symbol} {timeframe} data for {days} days...")
        
        try:
            while current_time < end_time_ms:
                params = {
                    'symbol': symbol,
                    'interval': timeframe,
                    'startTime': current_time,
                    'limit': 1000,  # Binance max limit
                }
                
                response = requests.get(
                    f"{cls.BASE_URL}/klines",
                    params=params,
                    timeout=10
                )
                
                if response.status_code != 200:
                    print(f"Error fetching data: {response.status_code}")
                    break
                
                data = response.json()
                
                if not data:
                    break
                
                all_data.extend(data)
                
                # Update current_time to the last candle's time
                current_time = data[-1][0] + 1
                
                # Rate limiting
                time.sleep(0.1)
        
        except Exception as e:
            print(f"Error: {e}")
        
        if not all_data:
            print(f"No data fetched for {symbol}")
            return pd.DataFrame()
        
        # Convert to DataFrame
        df = pd.DataFrame(all_data, columns=[
            'open_time', 'open', 'high', 'low', 'close', 'volume',
            'close_time', 'quote_asset_volume', 'number_of_trades',
            'taker_buy_base_asset_volume', 'taker_buy_quote_asset_volume', 'ignore'
        ])
        
        # Convert to appropriate types
        df['open_time'] = pd.to_datetime(df['open_time'], unit='ms')
        df['open'] = df['open'].astype(float)
        df['high'] = df['high'].astype(float)
        df['low'] = df['low'].astype(float)
        df['close'] = df['close'].astype(float)
        df['volume'] = df['volume'].astype(float)
        
        # Set index and select relevant columns
        df.set_index('open_time', inplace=True)
        df = df[['open', 'high', 'low', 'close', 'volume']]
        
        # Remove duplicates and sort
        df = df[~df.index.duplicated(keep='first')]
        df = df.sort_index()
        
        print(f"Fetched {len(df)} candles from {df.index[0]} to {df.index[-1]}")
        
        return df
    
    @classmethod
    def save_to_csv(cls, df: pd.DataFrame, filepath: str) -> None:
        """Save DataFrame to CSV"""
        df.to_csv(filepath)
        print(f"Saved data to {filepath}")
    
    @classmethod
    def load_from_csv(cls, filepath: str) -> pd.DataFrame:
        """Load DataFrame from CSV"""
        df = pd.read_csv(filepath, index_col=0, parse_dates=True)
        return df
