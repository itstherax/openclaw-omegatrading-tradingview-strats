# PineScript Source Code Files

This directory contains the original PineScript v5 source code for all 30 trading strategies extracted from TradingView's community indicators.

## Strategy Files

### RSI-Based Strategies
- `RSI_Simple.txt` - Simple RSI overbought/oversold (levels 70/30)
- `RSI_Divergence.txt` - RSI divergence-based entry signals
- `RSI_Trend_Confirm.txt` - RSI with trend confirmation filter (EMA50)
- `RSI_Multilevel.txt` - Multiple RSI threshold levels (25/75)
- `RSI_Stochastic_Combo.txt` - RSI combined with Stochastic indicator

### MACD-Based Strategies
- `MACD_Simple.txt` - Classic MACD crossover (12/26/9)
- `MACD_Histogram.txt` - MACD histogram divergence detection
- `MACD_Trend_Filter.txt` - MACD with EMA200 trend confirmation
- `MACD_Divergence.txt` - Positive/negative divergence detection
- `MACD_Extreme.txt` - Extreme value crossovers (zero-line crosses)

### Bollinger Bands Strategies
- `Bollinger_Bands_Simple.txt` - Band breakout strategy (20, 2.0)
- `Bollinger_Mean_Reversion.txt` - Mean reversion on band touches
- `Bollinger_Tightening.txt` - Volatility contraction signals
- `Bollinger_Extreme.txt` - Extreme moves with volume confirmation
- `Bollinger_Percent_B.txt` - %B indicator levels (20, 100)

### EMA Strategies
- `EMA_Simple.txt` - Golden Cross strategy (EMA21/EMA200)
- `EMA_Trend_Strength.txt` - Triple EMA alignment (21/50/200)
- `EMA_Price_Align.txt` - Price above/below EMA alignment
- `EMA_Velocity.txt` - EMA momentum/velocity detection
- `EMA_Multi.txt` - Multi-timeframe EMA confluence (9/21/50)

### Stochastic Strategies
- `Stochastic_Simple.txt` - K/D line crossover (14/3/3)
- `Stochastic_OB_OS.txt` - Overbought/oversold levels (80/20)
- `Stochastic_Divergence.txt` - K-line divergence detection
- `Stochastic_Smoothing.txt` - Smoothed Stochastic (5-period)
- `Stochastic_Trend.txt` - Stochastic with trend filter (EMA50)

### ATR-Based Strategies
- `ATR_Breakout.txt` - Volatility expansion breakouts (14)
- `ATR_Channel.txt` - ATR-based channel breakouts
- `ATR_Trend.txt` - ATR with trend following (EMA50)
- `ATR_Vol_Filter.txt` - Volatility filtering strategy
- `ATR_Range_Break.txt` - Range breakout with ATR confirmation

### Volume-Based Strategies
- `Volume_Confirm.txt` - Volume confirmation strategy

## Parameters Summary

| Indicator | Default Parameters |
|-----------|-------------------|
| RSI | Period: 14, Levels: 30/70 |
| MACD | Fast: 12, Slow: 26, Signal: 9 |
| Bollinger Bands | Period: 20, Std Dev: 2.0 |
| EMA | Various: 9/21/50/200 |
| Stochastic | %K: 14, %D: 3, Smoothing: 3 |
| ATR | Period: 14 |

## Source Information

All indicators are sourced from TradingView's Community Scripts:
- Platform: TradingView.com
- Script Type: Community Indicators
- Language: PineScript v5
- Category: Community (Editor's Picks, Top, Trending)

## How These Were Used

1. Each PineScript code was analyzed for trading logic
2. Entry/Exit conditions were extracted
3. Logic was translated to Python for backtesting
4. Backtests were run against 1 year of historical data
5. Performance metrics were calculated

## Implementation Notes

- All parameters are from the original TradingView scripts
- No parameter optimization was applied
- Conservative execution assumptions (0.1% slippage, 0.05% commission)
- Results reflect unoptimized strategy performance

## Using These Scripts in TradingView

To use any strategy in TradingView:

1. Go to https://www.tradingview.com/chart/
2. Select "Pine Script Editor" (bottom of chart)
3. Copy the entire content of any .txt file
4. Paste into the editor
5. Click "Add to Chart"
6. Configure alerts as needed

## Additional Notes

- All strategies are long-only (no shorting)
- Strategies use market orders for execution
- Position sizing in backtests: 1% of account per trade
- All backtests use BTC/USDT and ETH/USDT pairs
- Timeframe: 15-minute candles
- Period: 1 year of historical data

---

For detailed analysis and backtest results, see `../results.csv` and `../README.md`
