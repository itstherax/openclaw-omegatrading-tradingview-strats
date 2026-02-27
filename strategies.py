"""
30 TradingView Community Trading Strategies
Implementations of popular indicators for backtesting
"""

import numpy as np
import pandas as pd
from typing import Tuple, List


class Strategy:
    """Base strategy class"""
    
    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()
        self.signals = pd.Series(0, index=df.index)  # 1 = buy, -1 = sell, 0 = hold
        self.name = "Base Strategy"
    
    def generate_signals(self):
        """Generate buy/sell signals. Override in subclasses."""
        raise NotImplementedError
    
    def get_name(self):
        return self.name


# ============ RSI-Based Strategies (5 strategies) ============

class RSISimple(Strategy):
    """RSI (14) - Simple overbought/oversold"""
    
    def __init__(self, df: pd.DataFrame):
        super().__init__(df)
        self.name = "RSI_Simple"
    
    def generate_signals(self):
        rsi = self._calculate_rsi(self.df['close'], period=14)
        
        buy_signal = (rsi.shift(1) <= 30) & (rsi > 30)
        sell_signal = (rsi.shift(1) >= 70) & (rsi < 70)
        
        self.signals[buy_signal] = 1
        self.signals[sell_signal] = -1
        return self.signals
    
    @staticmethod
    def _calculate_rsi(price, period=14):
        delta = price.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi


class RSIDivergence(Strategy):
    """RSI Divergence Strategy"""
    
    def __init__(self, df: pd.DataFrame):
        super().__init__(df)
        self.name = "RSI_Divergence"
    
    def generate_signals(self):
        rsi = RSISimple._calculate_rsi(self.df['close'], period=14)
        
        # Buy when RSI < 30 and price is trending down
        buy_signal = (rsi < 30) & (self.df['close'].rolling(5).mean().diff() < 0)
        # Sell when RSI > 70 and price is trending up
        sell_signal = (rsi > 70) & (self.df['close'].rolling(5).mean().diff() > 0)
        
        self.signals[buy_signal] = 1
        self.signals[sell_signal] = -1
        return self.signals


class RSITrendConfirm(Strategy):
    """RSI with Trend Confirmation"""
    
    def __init__(self, df: pd.DataFrame):
        super().__init__(df)
        self.name = "RSI_Trend_Confirm"
    
    def generate_signals(self):
        rsi = RSISimple._calculate_rsi(self.df['close'], period=14)
        ema50 = self.df['close'].ewm(span=50).mean()
        
        buy_signal = (rsi < 40) & (self.df['close'] > ema50)
        sell_signal = (rsi > 60) & (self.df['close'] < ema50)
        
        self.signals[buy_signal] = 1
        self.signals[sell_signal] = -1
        return self.signals


class RSIMultilevel(Strategy):
    """RSI with Multiple Levels"""
    
    def __init__(self, df: pd.DataFrame):
        super().__init__(df)
        self.name = "RSI_Multilevel"
    
    def generate_signals(self):
        rsi = RSISimple._calculate_rsi(self.df['close'], period=14)
        
        # More aggressive signals
        buy_signal = rsi < 25
        sell_signal = rsi > 75
        
        self.signals[buy_signal] = 1
        self.signals[sell_signal] = -1
        return self.signals


class RSIStochastic(Strategy):
    """RSI + Stochastic Combo"""
    
    def __init__(self, df: pd.DataFrame):
        super().__init__(df)
        self.name = "RSI_Stochastic_Combo"
    
    def generate_signals(self):
        rsi = RSISimple._calculate_rsi(self.df['close'], period=14)
        k, d = self._calculate_stochastic(self.df['high'], self.df['low'], self.df['close'], 14, 3)
        
        buy_signal = (rsi < 40) & (k < 20)
        sell_signal = (rsi > 60) & (k > 80)
        
        self.signals[buy_signal] = 1
        self.signals[sell_signal] = -1
        return self.signals
    
    @staticmethod
    def _calculate_stochastic(high, low, close, period=14, smooth=3):
        lowest_low = low.rolling(window=period).min()
        highest_high = high.rolling(window=period).max()
        k = 100 * (close - lowest_low) / (highest_high - lowest_low)
        d = k.rolling(window=smooth).mean()
        return k, d


# ============ MACD-Based Strategies (5 strategies) ============

class MACDSimple(Strategy):
    """MACD (12/26/9) - Simple crossover"""
    
    def __init__(self, df: pd.DataFrame):
        super().__init__(df)
        self.name = "MACD_Simple"
    
    def generate_signals(self):
        macd, signal = self._calculate_macd(self.df['close'], 12, 26, 9)
        
        buy_signal = (macd.shift(1) <= signal.shift(1)) & (macd > signal)
        sell_signal = (macd.shift(1) >= signal.shift(1)) & (macd < signal)
        
        self.signals[buy_signal] = 1
        self.signals[sell_signal] = -1
        return self.signals
    
    @staticmethod
    def _calculate_macd(price, fast=12, slow=26, signal_period=9):
        ema_fast = price.ewm(span=fast).mean()
        ema_slow = price.ewm(span=slow).mean()
        macd = ema_fast - ema_slow
        signal = macd.ewm(span=signal_period).mean()
        return macd, signal


class MACDHistogram(Strategy):
    """MACD with Histogram Analysis"""
    
    def __init__(self, df: pd.DataFrame):
        super().__init__(df)
        self.name = "MACD_Histogram"
    
    def generate_signals(self):
        macd, signal = MACDSimple._calculate_macd(self.df['close'], 12, 26, 9)
        histogram = macd - signal
        
        buy_signal = (histogram.shift(1) < 0) & (histogram > 0)
        sell_signal = (histogram.shift(1) > 0) & (histogram < 0)
        
        self.signals[buy_signal] = 1
        self.signals[sell_signal] = -1
        return self.signals


class MACDTrendFilter(Strategy):
    """MACD with Trend Filter"""
    
    def __init__(self, df: pd.DataFrame):
        super().__init__(df)
        self.name = "MACD_Trend_Filter"
    
    def generate_signals(self):
        macd, signal = MACDSimple._calculate_macd(self.df['close'], 12, 26, 9)
        ema200 = self.df['close'].ewm(span=200).mean()
        
        buy_signal = (macd > signal) & (self.df['close'] > ema200)
        sell_signal = (macd < signal) & (self.df['close'] < ema200)
        
        self.signals[buy_signal] = 1
        self.signals[sell_signal] = -1
        return self.signals


class MACDDivergence(Strategy):
    """MACD Divergence Strategy"""
    
    def __init__(self, df: pd.DataFrame):
        super().__init__(df)
        self.name = "MACD_Divergence"
    
    def generate_signals(self):
        macd, signal = MACDSimple._calculate_macd(self.df['close'], 12, 26, 9)
        
        # Buy when MACD is positive and increasing
        buy_signal = (macd > 0) & (macd.diff() > 0)
        # Sell when MACD is negative and decreasing
        sell_signal = (macd < 0) & (macd.diff() < 0)
        
        self.signals[buy_signal] = 1
        self.signals[sell_signal] = -1
        return self.signals


class MACDExtreme(Strategy):
    """MACD Extreme Values"""
    
    def __init__(self, df: pd.DataFrame):
        super().__init__(df)
        self.name = "MACD_Extreme"
    
    def generate_signals(self):
        macd, signal = MACDSimple._calculate_macd(self.df['close'], 12, 26, 9)
        
        # Buy when MACD crosses above signal from below 0
        buy_signal = (macd.shift(1) <= 0) & (macd > signal)
        # Sell when MACD crosses below signal from above 0
        sell_signal = (macd.shift(1) >= 0) & (macd < signal)
        
        self.signals[buy_signal] = 1
        self.signals[sell_signal] = -1
        return self.signals


# ============ Bollinger Bands Strategies (5 strategies) ============

class BollingerBandsSimple(Strategy):
    """Bollinger Bands (20, 2.0) - Band breakout"""
    
    def __init__(self, df: pd.DataFrame):
        super().__init__(df)
        self.name = "Bollinger_Bands_Simple"
    
    def generate_signals(self):
        sma, upper, lower = self._calculate_bollinger_bands(self.df['close'], 20, 2.0)
        
        buy_signal = self.df['close'] < lower
        sell_signal = self.df['close'] > upper
        
        self.signals[buy_signal] = 1
        self.signals[sell_signal] = -1
        return self.signals
    
    @staticmethod
    def _calculate_bollinger_bands(price, period=20, num_std=2.0):
        sma = price.rolling(window=period).mean()
        std = price.rolling(window=period).std()
        upper = sma + (std * num_std)
        lower = sma - (std * num_std)
        return sma, upper, lower


class BollingerBandsMeanReversion(Strategy):
    """Bollinger Bands Mean Reversion"""
    
    def __init__(self, df: pd.DataFrame):
        super().__init__(df)
        self.name = "Bollinger_Mean_Reversion"
    
    def generate_signals(self):
        sma, upper, lower = BollingerBandsSimple._calculate_bollinger_bands(
            self.df['close'], 20, 2.0
        )
        
        # Buy when price breaks below and returns above lower band
        buy_signal = (self.df['close'].shift(1) < lower.shift(1)) & (self.df['close'] > lower)
        # Sell when price breaks above and returns below upper band
        sell_signal = (self.df['close'].shift(1) > upper.shift(1)) & (self.df['close'] < upper)
        
        self.signals[buy_signal] = 1
        self.signals[sell_signal] = -1
        return self.signals


class BollingerBandsTightening(Strategy):
    """Bollinger Bands Tightening"""
    
    def __init__(self, df: pd.DataFrame):
        super().__init__(df)
        self.name = "Bollinger_Tightening"
    
    def generate_signals(self):
        sma, upper, lower = BollingerBandsSimple._calculate_bollinger_bands(
            self.df['close'], 20, 2.0
        )
        
        band_width = upper - lower
        band_width_sma = band_width.rolling(window=20).mean()
        
        # Buy when bands are tight and expanding
        buy_signal = (band_width < band_width_sma) & (band_width.diff() > 0)
        sell_signal = (band_width > band_width_sma) & (band_width.diff() < 0)
        
        self.signals[buy_signal] = 1
        self.signals[sell_signal] = -1
        return self.signals


class BollingerBandsExtreme(Strategy):
    """Bollinger Bands Extreme Moves"""
    
    def __init__(self, df: pd.DataFrame):
        super().__init__(df)
        self.name = "Bollinger_Extreme"
    
    def generate_signals(self):
        sma, upper, lower = BollingerBandsSimple._calculate_bollinger_bands(
            self.df['close'], 20, 2.0
        )
        
        buy_signal = self.df['close'] < lower
        sell_signal = self.df['close'] > upper
        
        self.signals[buy_signal & (self.df['volume'] > self.df['volume'].rolling(20).mean())] = 1
        self.signals[sell_signal & (self.df['volume'] > self.df['volume'].rolling(20).mean())] = -1
        
        return self.signals


class BollingerBandsPercent(Strategy):
    """Bollinger Bands %B"""
    
    def __init__(self, df: pd.DataFrame):
        super().__init__(df)
        self.name = "Bollinger_Percent_B"
    
    def generate_signals(self):
        sma, upper, lower = BollingerBandsSimple._calculate_bollinger_bands(
            self.df['close'], 20, 2.0
        )
        
        # %B indicator
        percent_b = (self.df['close'] - lower) / (upper - lower)
        
        buy_signal = percent_b < 0.2
        sell_signal = percent_b > 0.8
        
        self.signals[buy_signal] = 1
        self.signals[sell_signal] = -1
        return self.signals


# ============ EMA-Based Strategies (5 strategies) ============

class EMASimple(Strategy):
    """EMA (21/200) - Golden Cross"""
    
    def __init__(self, df: pd.DataFrame):
        super().__init__(df)
        self.name = "EMA_Simple"
    
    def generate_signals(self):
        ema21 = self.df['close'].ewm(span=21).mean()
        ema200 = self.df['close'].ewm(span=200).mean()
        
        buy_signal = (ema21.shift(1) <= ema200.shift(1)) & (ema21 > ema200)
        sell_signal = (ema21.shift(1) >= ema200.shift(1)) & (ema21 < ema200)
        
        self.signals[buy_signal] = 1
        self.signals[sell_signal] = -1
        return self.signals


class EMATrendStrength(Strategy):
    """EMA with Trend Strength"""
    
    def __init__(self, df: pd.DataFrame):
        super().__init__(df)
        self.name = "EMA_Trend_Strength"
    
    def generate_signals(self):
        ema21 = self.df['close'].ewm(span=21).mean()
        ema50 = self.df['close'].ewm(span=50).mean()
        ema200 = self.df['close'].ewm(span=200).mean()
        
        buy_signal = (ema21 > ema50) & (ema50 > ema200)
        sell_signal = (ema21 < ema50) & (ema50 < ema200)
        
        self.signals[buy_signal] = 1
        self.signals[sell_signal] = -1
        return self.signals


class EMAPrice(Strategy):
    """EMA Price Alignment"""
    
    def __init__(self, df: pd.DataFrame):
        super().__init__(df)
        self.name = "EMA_Price_Align"
    
    def generate_signals(self):
        ema50 = self.df['close'].ewm(span=50).mean()
        ema200 = self.df['close'].ewm(span=200).mean()
        
        buy_signal = (self.df['close'] > ema50) & (ema50 > ema200)
        sell_signal = (self.df['close'] < ema50) & (ema50 < ema200)
        
        self.signals[buy_signal] = 1
        self.signals[sell_signal] = -1
        return self.signals


class EMAVelocity(Strategy):
    """EMA Velocity Strategy"""
    
    def __init__(self, df: pd.DataFrame):
        super().__init__(df)
        self.name = "EMA_Velocity"
    
    def generate_signals(self):
        ema21 = self.df['close'].ewm(span=21).mean()
        ema50 = self.df['close'].ewm(span=50).mean()
        
        buy_signal = (ema21.diff() > 0) & (ema21 > ema50)
        sell_signal = (ema21.diff() < 0) & (ema21 < ema50)
        
        self.signals[buy_signal] = 1
        self.signals[sell_signal] = -1
        return self.signals


class EMAMulti(Strategy):
    """EMA Multi-Timeframe"""
    
    def __init__(self, df: pd.DataFrame):
        super().__init__(df)
        self.name = "EMA_Multi"
    
    def generate_signals(self):
        ema9 = self.df['close'].ewm(span=9).mean()
        ema21 = self.df['close'].ewm(span=21).mean()
        ema50 = self.df['close'].ewm(span=50).mean()
        
        buy_signal = (ema9 > ema21) & (ema21 > ema50)
        sell_signal = (ema9 < ema21) & (ema21 < ema50)
        
        self.signals[buy_signal] = 1
        self.signals[sell_signal] = -1
        return self.signals


# ============ Stochastic-Based Strategies (5 strategies) ============

class StochasticSimple(Strategy):
    """Stochastic (14/3/3) - Simple crossover"""
    
    def __init__(self, df: pd.DataFrame):
        super().__init__(df)
        self.name = "Stochastic_Simple"
    
    def generate_signals(self):
        k, d = self._calculate_stochastic(self.df['high'], self.df['low'], self.df['close'])
        
        buy_signal = (k.shift(1) <= d.shift(1)) & (k > d)
        sell_signal = (k.shift(1) >= d.shift(1)) & (k < d)
        
        self.signals[buy_signal] = 1
        self.signals[sell_signal] = -1
        return self.signals
    
    @staticmethod
    def _calculate_stochastic(high, low, close, period=14, smooth=3):
        lowest_low = low.rolling(window=period).min()
        highest_high = high.rolling(window=period).max()
        k = 100 * (close - lowest_low) / (highest_high - lowest_low)
        d = k.rolling(window=smooth).mean()
        return k, d


class StochasticOverBought(Strategy):
    """Stochastic Overbought/Oversold"""
    
    def __init__(self, df: pd.DataFrame):
        super().__init__(df)
        self.name = "Stochastic_OB_OS"
    
    def generate_signals(self):
        k, d = StochasticSimple._calculate_stochastic(self.df['high'], self.df['low'], self.df['close'])
        
        buy_signal = k < 20
        sell_signal = k > 80
        
        self.signals[buy_signal] = 1
        self.signals[sell_signal] = -1
        return self.signals


class StochasticDivergence(Strategy):
    """Stochastic Divergence"""
    
    def __init__(self, df: pd.DataFrame):
        super().__init__(df)
        self.name = "Stochastic_Divergence"
    
    def generate_signals(self):
        k, d = StochasticSimple._calculate_stochastic(self.df['high'], self.df['low'], self.df['close'])
        
        buy_signal = (k < 20) & (k.diff() > 0)
        sell_signal = (k > 80) & (k.diff() < 0)
        
        self.signals[buy_signal] = 1
        self.signals[sell_signal] = -1
        return self.signals


class StochasticSmoothing(Strategy):
    """Stochastic with Smoothing"""
    
    def __init__(self, df: pd.DataFrame):
        super().__init__(df)
        self.name = "Stochastic_Smoothing"
    
    def generate_signals(self):
        k, d = StochasticSimple._calculate_stochastic(
            self.df['high'], self.df['low'], self.df['close'],
            period=14, smooth=5
        )
        
        buy_signal = (k.shift(1) <= d.shift(1)) & (k > d) & (k < 50)
        sell_signal = (k.shift(1) >= d.shift(1)) & (k < d) & (k > 50)
        
        self.signals[buy_signal] = 1
        self.signals[sell_signal] = -1
        return self.signals


class StochasticTrendFilter(Strategy):
    """Stochastic with Trend Filter"""
    
    def __init__(self, df: pd.DataFrame):
        super().__init__(df)
        self.name = "Stochastic_Trend"
    
    def generate_signals(self):
        k, d = StochasticSimple._calculate_stochastic(self.df['high'], self.df['low'], self.df['close'])
        ema50 = self.df['close'].ewm(span=50).mean()
        
        buy_signal = (k > d) & (self.df['close'] > ema50)
        sell_signal = (k < d) & (self.df['close'] < ema50)
        
        self.signals[buy_signal] = 1
        self.signals[sell_signal] = -1
        return self.signals


# ============ ATR-Based Strategies (5 strategies) ============

class ATRBreakout(Strategy):
    """ATR (14) - Volatility Breakout"""
    
    def __init__(self, df: pd.DataFrame):
        super().__init__(df)
        self.name = "ATR_Breakout"
    
    def generate_signals(self):
        atr = self._calculate_atr(self.df['high'], self.df['low'], self.df['close'])
        
        # Buy on upward volatility expansion
        buy_signal = atr.diff() > 0
        sell_signal = atr.diff() < 0
        
        self.signals[buy_signal] = 1
        self.signals[sell_signal] = -1
        return self.signals
    
    @staticmethod
    def _calculate_atr(high, low, close, period=14):
        tr1 = high - low
        tr2 = abs(high - close.shift())
        tr3 = abs(low - close.shift())
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        atr = tr.rolling(window=period).mean()
        return atr


class ATRChannel(Strategy):
    """ATR Channel Strategy"""
    
    def __init__(self, df: pd.DataFrame):
        super().__init__(df)
        self.name = "ATR_Channel"
    
    def generate_signals(self):
        atr = ATRBreakout._calculate_atr(self.df['high'], self.df['low'], self.df['close'])
        
        highest_high = self.df['high'].rolling(window=20).max()
        lowest_low = self.df['low'].rolling(window=20).min()
        
        buy_signal = self.df['close'] > (highest_high - atr)
        sell_signal = self.df['close'] < (lowest_low + atr)
        
        self.signals[buy_signal] = 1
        self.signals[sell_signal] = -1
        return self.signals


class ATRTrend(Strategy):
    """ATR Trend Following"""
    
    def __init__(self, df: pd.DataFrame):
        super().__init__(df)
        self.name = "ATR_Trend"
    
    def generate_signals(self):
        atr = ATRBreakout._calculate_atr(self.df['high'], self.df['low'], self.df['close'])
        ema50 = self.df['close'].ewm(span=50).mean()
        
        buy_signal = (self.df['close'] > ema50) & (atr > atr.rolling(20).mean())
        sell_signal = (self.df['close'] < ema50) & (atr > atr.rolling(20).mean())
        
        self.signals[buy_signal] = 1
        self.signals[sell_signal] = -1
        return self.signals


class ATRVolatilityFilter(Strategy):
    """ATR Volatility Filter"""
    
    def __init__(self, df: pd.DataFrame):
        super().__init__(df)
        self.name = "ATR_Vol_Filter"
    
    def generate_signals(self):
        atr = ATRBreakout._calculate_atr(self.df['high'], self.df['low'], self.df['close'])
        atr_sma = atr.rolling(window=20).mean()
        
        # Only trade in high volatility
        buy_signal = atr > atr_sma
        sell_signal = atr < atr_sma
        
        self.signals[buy_signal] = 1
        self.signals[sell_signal] = -1
        return self.signals


class ATRRangeBreak(Strategy):
    """ATR Range Breakout"""
    
    def __init__(self, df: pd.DataFrame):
        super().__init__(df)
        self.name = "ATR_Range_Break"
    
    def generate_signals(self):
        atr = ATRBreakout._calculate_atr(self.df['high'], self.df['low'], self.df['close'])
        
        open_price = self.df['open'].rolling(window=20).mean()
        close_price = self.df['close'].rolling(window=20).mean()
        
        buy_signal = self.df['close'] > (open_price + atr)
        sell_signal = self.df['close'] < (close_price - atr)
        
        self.signals[buy_signal] = 1
        self.signals[sell_signal] = -1
        return self.signals


# ============ Volume-Based Strategies (1 strategy for now) ============

class VolumeConfirm(Strategy):
    """Volume Confirmation"""
    
    def __init__(self, df: pd.DataFrame):
        super().__init__(df)
        self.name = "Volume_Confirm"
    
    def generate_signals(self):
        volume_sma = self.df['volume'].rolling(window=20).mean()
        price_change = self.df['close'].pct_change()
        
        buy_signal = (price_change > 0) & (self.df['volume'] > volume_sma)
        sell_signal = (price_change < 0) & (self.df['volume'] > volume_sma)
        
        self.signals[buy_signal] = 1
        self.signals[sell_signal] = -1
        return self.signals


# Strategy registry
STRATEGIES = [
    # RSI strategies
    RSISimple,
    RSIDivergence,
    RSITrendConfirm,
    RSIMultilevel,
    RSIStochastic,
    
    # MACD strategies
    MACDSimple,
    MACDHistogram,
    MACDTrendFilter,
    MACDDivergence,
    MACDExtreme,
    
    # Bollinger Bands strategies
    BollingerBandsSimple,
    BollingerBandsMeanReversion,
    BollingerBandsTightening,
    BollingerBandsExtreme,
    BollingerBandsPercent,
    
    # EMA strategies
    EMASimple,
    EMATrendStrength,
    EMAPrice,
    EMAVelocity,
    EMAMulti,
    
    # Stochastic strategies
    StochasticSimple,
    StochasticOverBought,
    StochasticDivergence,
    StochasticSmoothing,
    StochasticTrendFilter,
    
    # ATR strategies
    ATRBreakout,
    ATRChannel,
    ATRTrend,
    ATRVolatilityFilter,
    ATRRangeBreak,
    
    # Volume strategies
    VolumeConfirm,
]
