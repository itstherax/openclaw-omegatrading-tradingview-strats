"""
Main backtesting runner for TradingView strategies
"""

import os
import sys
import pandas as pd
import numpy as np
from datetime import datetime
import json
import traceback

# Add project to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from backtesting_engine import BacktestEngine, Trade
from data_fetcher import BinanceDataFetcher
from strategies import STRATEGIES


class BacktestRunner:
    """Run all backtests and collect results"""
    
    def __init__(self, data_dir: str = './data'):
        self.data_dir = data_dir
        self.results = []
        os.makedirs(data_dir, exist_ok=True)
    
    def fetch_data(self, symbol: str, timeframe: str = '15m', days: int = 365) -> pd.DataFrame:
        """Fetch historical data for a trading pair"""
        
        csv_path = os.path.join(self.data_dir, f"{symbol}_{timeframe}_{days}d.csv")
        
        # Try to load from cache first
        if os.path.exists(csv_path):
            print(f"Loading {symbol} data from cache...")
            return BinanceDataFetcher.load_from_csv(csv_path)
        
        # Fetch from Binance
        print(f"Fetching {symbol} data from Binance...")
        df = BinanceDataFetcher.fetch_historical_data(symbol, timeframe, days)
        
        if not df.empty:
            BinanceDataFetcher.save_to_csv(df, csv_path)
        
        return df
    
    def run_backtest(
        self,
        strategy_class,
        df: pd.DataFrame,
        pair: str,
    ) -> dict:
        """Run a single backtest"""
        
        try:
            # Generate signals
            strategy = strategy_class(df)
            signals = strategy.generate_signals()
            
            # Run backtest engine
            engine = BacktestEngine()
            
            for idx in range(len(df)):
                row = df.iloc[idx]
                signal = signals.iloc[idx]
                
                if signal == 1:  # Buy signal
                    engine.enter_position(idx, row['open'], df.index[idx])
                elif signal == -1:  # Sell signal
                    engine.exit_position(idx, row['close'], df.index[idx])
                
                # Track equity
                if idx == len(df) - 1:
                    # Close any open position at end
                    if engine.position:
                        engine.exit_position(idx, row['close'], df.index[idx])
            
            # Calculate metrics
            metrics = engine.calculate_metrics(df)
            metrics['strategy_name'] = strategy.get_name()
            metrics['pair'] = pair
            metrics['trades'] = engine.trades
            
            return metrics
        
        except Exception as e:
            print(f"Error backtesting {strategy_class.__name__} on {pair}: {e}")
            traceback.print_exc()
            return None
    
    def run_all_backtests(self, pairs: list = None, timeframe: str = '15m') -> pd.DataFrame:
        """Run all strategies on all pairs"""
        
        if pairs is None:
            pairs = ['BTCUSDT', 'ETHUSDT']
        
        all_results = []
        
        # Use only the first 30 strategies
        strategies_to_test = STRATEGIES[:30]
        
        print(f"\nRunning {len(strategies_to_test)} strategies on {len(pairs)} pairs")
        print(f"Total backtests: {len(strategies_to_test) * len(pairs)}\n")
        
        for pair in pairs:
            print(f"\n{'='*60}")
            print(f"Fetching data for {pair}...")
            print(f"{'='*60}")
            
            df = self.fetch_data(pair, timeframe)
            
            if df.empty:
                print(f"Failed to fetch data for {pair}")
                continue
            
            print(f"Data loaded: {len(df)} candles from {df.index[0]} to {df.index[-1]}\n")
            
            for idx, strategy_class in enumerate(strategies_to_test):
                print(f"[{idx+1}/{len(strategies_to_test)}] Running {strategy_class.__name__} on {pair}...")
                
                result = self.run_backtest(strategy_class, df, pair)
                
                if result:
                    all_results.append(result)
                    
                    # Print summary
                    print(f"  Net Profit: ${result['net_profit']:.2f}")
                    print(f"  ROI: {result['roi_pct']:.2f}%")
                    print(f"  Trades: {result['num_trades']}")
                    print(f"  Win Rate: {result['win_rate']:.2f}%")
                    print(f"  Sharpe: {result['sharpe_ratio']:.2f}")
                    print(f"  Max DD: {result['max_drawdown_pct']:.2f}%")
                    print()
        
        # Convert to DataFrame
        results_df = pd.DataFrame(all_results)
        
        # Remove trades column for CSV
        results_df_export = results_df.drop('trades', axis=1)
        
        return results_df_export


def main():
    """Main execution"""
    
    print("\n" + "="*60)
    print("OpenClaw TradingView Strategy Backtesting Engine")
    print("="*60 + "\n")
    
    runner = BacktestRunner('./data')
    
    # Run backtests
    results_df = runner.run_all_backtests(
        pairs=['BTCUSDT', 'ETHUSDT'],
        timeframe='15m'
    )
    
    if not results_df.empty:
        # Save results to CSV
        csv_path = 'results.csv'
        results_df.to_csv(csv_path, index=False)
        print(f"\n{'='*60}")
        print(f"Results saved to {csv_path}")
        print(f"{'='*60}\n")
        
        # Display summary statistics
        print("\nSummary Statistics:")
        print("-" * 60)
        print(f"Total Backtests: {len(results_df)}")
        print(f"Strategies Tested: {results_df['strategy_name'].nunique()}")
        print(f"Pairs Tested: {results_df['pair'].nunique()}")
        print(f"\nROI Statistics:")
        print(f"  Mean: {results_df['roi_pct'].mean():.2f}%")
        print(f"  Median: {results_df['roi_pct'].median():.2f}%")
        print(f"  Min: {results_df['roi_pct'].min():.2f}%")
        print(f"  Max: {results_df['roi_pct'].max():.2f}%")
        
        print(f"\nMax Drawdown Statistics:")
        print(f"  Mean: {results_df['max_drawdown_pct'].mean():.2f}%")
        print(f"  Median: {results_df['max_drawdown_pct'].median():.2f}%")
        print(f"  Min: {results_df['max_drawdown_pct'].min():.2f}%")
        print(f"  Max: {results_df['max_drawdown_pct'].max():.2f}%")
        
        print(f"\nWin Rate Statistics:")
        print(f"  Mean: {results_df['win_rate'].mean():.2f}%")
        print(f"  Median: {results_df['win_rate'].median():.2f}%")
        
        # Top performers
        print(f"\n{'='*60}")
        print("Top 10 Strategies by ROI:")
        print(f"{'='*60}")
        top_10 = results_df.nlargest(10, 'roi_pct')[
            ['strategy_name', 'pair', 'roi_pct', 'num_trades', 'win_rate', 'sharpe_ratio']
        ]
        print(top_10.to_string(index=False))
        
        print(f"\n{'='*60}")
        print("Bottom 10 Strategies by ROI:")
        print(f"{'='*60}")
        bottom_10 = results_df.nsmallest(10, 'roi_pct')[
            ['strategy_name', 'pair', 'roi_pct', 'num_trades', 'win_rate', 'sharpe_ratio']
        ]
        print(bottom_10.to_string(index=False))
    
    else:
        print("No results generated. Check data fetching and strategy implementation.")


if __name__ == '__main__':
    main()
