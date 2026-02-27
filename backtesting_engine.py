"""
OpenClaw TradingView Strategy Backtesting Engine
Core backtesting framework for cryptocurrency trading strategies
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from dataclasses import dataclass
from typing import List, Tuple, Dict, Optional
import json


@dataclass
class Trade:
    """Represents a single trade"""
    entry_time: datetime
    entry_price: float
    entry_size: float
    exit_time: datetime
    exit_price: float
    profit_loss: float
    profit_loss_pct: float
    bars_held: int


class BacktestEngine:
    """
    Main backtesting engine with realistic assumptions
    - Slippage: 0.1%
    - Commission: 0.05% per side (0.1% total per trade)
    - Position sizing: 1% of account per trade
    - Fills: Next candle's open price
    """
    
    def __init__(
        self,
        initial_capital: float = 10000,
        position_size_pct: float = 1.0,
        slippage_pct: float = 0.1,
        commission_pct: float = 0.05,
    ):
        self.initial_capital = initial_capital
        self.position_size_pct = position_size_pct
        self.slippage_pct = slippage_pct
        self.commission_pct = commission_pct
        
        # Tracking
        self.trades: List[Trade] = []
        self.equity_curve: List[float] = []
        self.cash = initial_capital
        self.position = None  # {'entry_idx', 'entry_price', 'size', 'entry_time'}
        self.account_balance = initial_capital
        
    def apply_slippage_and_commission(
        self, 
        price: float, 
        direction: str = 'entry'
    ) -> float:
        """Apply realistic slippage and commission"""
        slippage = price * (self.slippage_pct / 100)
        commission = price * (self.commission_pct / 100)
        
        if direction == 'entry':
            return price + slippage + commission
        else:  # exit
            return price - slippage - commission
    
    def calculate_position_size(self, price: float) -> float:
        """Calculate position size based on % of account"""
        risk_capital = self.account_balance * (self.position_size_pct / 100)
        return risk_capital / price
    
    def enter_position(
        self,
        idx: int,
        entry_price: float,
        bar_time: datetime,
    ) -> None:
        """Enter a long position"""
        if self.position is not None:
            return  # Already in position
        
        # Apply slippage and commission
        actual_entry_price = self.apply_slippage_and_commission(entry_price, 'entry')
        
        # Calculate position size
        position_size = self.calculate_position_size(actual_entry_price)
        
        # Check if we have enough capital
        cost = position_size * actual_entry_price
        if cost > self.account_balance:
            position_size = self.account_balance / actual_entry_price
        
        self.position = {
            'entry_idx': idx,
            'entry_price': actual_entry_price,
            'size': position_size,
            'entry_time': bar_time,
        }
    
    def exit_position(
        self,
        idx: int,
        exit_price: float,
        bar_time: datetime,
    ) -> None:
        """Exit the position"""
        if self.position is None:
            return
        
        # Apply slippage and commission
        actual_exit_price = self.apply_slippage_and_commission(exit_price, 'exit')
        
        entry_price = self.position['entry_price']
        size = self.position['size']
        
        profit_loss = (actual_exit_price - entry_price) * size
        profit_loss_pct = ((actual_exit_price - entry_price) / entry_price) * 100
        
        bars_held = idx - self.position['entry_idx']
        
        trade = Trade(
            entry_time=self.position['entry_time'],
            entry_price=entry_price,
            entry_size=size,
            exit_time=bar_time,
            exit_price=actual_exit_price,
            profit_loss=profit_loss,
            profit_loss_pct=profit_loss_pct,
            bars_held=bars_held,
        )
        
        self.trades.append(trade)
        
        # Update account balance
        self.account_balance += profit_loss
        
        self.position = None
    
    def get_equity_curve(self, df: pd.DataFrame) -> List[float]:
        """Generate equity curve at each bar"""
        equity = [self.initial_capital]
        current_balance = self.initial_capital
        
        for idx, row in df.iterrows():
            if self.position:
                # Unrealized P&L
                current_price = row['close']
                unrealized_pnl = (current_price - self.position['entry_price']) * self.position['size']
                current_balance = self.initial_capital + sum(t.profit_loss for t in self.trades) + unrealized_pnl
            else:
                current_balance = self.initial_capital + sum(t.profit_loss for t in self.trades)
            
            equity.append(current_balance)
        
        return equity
    
    def calculate_metrics(self, df: pd.DataFrame) -> Dict:
        """Calculate comprehensive backtest metrics"""
        if not self.trades:
            return {
                'net_profit': 0,
                'roi_pct': 0,
                'cagr_pct': 0,
                'num_trades': 0,
                'win_rate': 0,
                'profit_factor': 0,
                'sharpe_ratio': 0,
                'sortino_ratio': 0,
                'max_drawdown_pct': 0,
                'expected_value': 0,
                'avg_win': 0,
                'avg_loss': 0,
            }
        
        # Basic metrics
        net_profit = sum(t.profit_loss for t in self.trades)
        roi_pct = (net_profit / self.initial_capital) * 100
        num_trades = len(self.trades)
        
        # Win/Loss metrics
        winning_trades = [t for t in self.trades if t.profit_loss > 0]
        losing_trades = [t for t in self.trades if t.profit_loss < 0]
        
        win_rate = (len(winning_trades) / num_trades * 100) if num_trades > 0 else 0
        
        # Profit factor
        gross_profit = sum(t.profit_loss for t in winning_trades) if winning_trades else 0
        gross_loss = abs(sum(t.profit_loss for t in losing_trades)) if losing_trades else 0
        profit_factor = gross_profit / gross_loss if gross_loss > 0 else (gross_profit if gross_profit > 0 else 0)
        
        # Average win/loss
        avg_win = gross_profit / len(winning_trades) if winning_trades else 0
        avg_loss = gross_loss / len(losing_trades) if losing_trades else 0
        
        # Expected value
        expected_value = (win_rate / 100 * avg_win) - ((100 - win_rate) / 100 * avg_loss)
        
        # CAGR
        start_date = df.index[0]
        end_date = df.index[-1]
        years = (end_date - start_date).days / 365.25
        
        final_value = self.initial_capital + net_profit
        if years > 0 and self.initial_capital > 0:
            cagr_pct = ((final_value / self.initial_capital) ** (1 / years) - 1) * 100
        else:
            cagr_pct = 0
        
        # Sharpe and Sortino ratios
        equity_curve = self.get_equity_curve(df)
        returns = np.diff(equity_curve) / np.array(equity_curve[:-1])
        
        if len(returns) > 0:
            annual_return = np.mean(returns) * 252
            annual_std = np.std(returns) * np.sqrt(252)
            sharpe_ratio = annual_return / annual_std if annual_std > 0 else 0
            
            # Sortino (only downside volatility)
            downside_returns = returns[returns < 0]
            downside_std = np.std(downside_returns) * np.sqrt(252) if len(downside_returns) > 0 else 0
            sortino_ratio = annual_return / downside_std if downside_std > 0 else 0
        else:
            sharpe_ratio = 0
            sortino_ratio = 0
        
        # Max drawdown
        equity_array = np.array(equity_curve)
        running_max = np.maximum.accumulate(equity_array)
        drawdown = (equity_array - running_max) / running_max
        max_drawdown_pct = np.min(drawdown) * 100 if len(drawdown) > 0 else 0
        
        return {
            'net_profit': round(net_profit, 2),
            'roi_pct': round(roi_pct, 2),
            'cagr_pct': round(cagr_pct, 2),
            'num_trades': num_trades,
            'win_rate': round(win_rate, 2),
            'profit_factor': round(profit_factor, 2),
            'sharpe_ratio': round(sharpe_ratio, 2),
            'sortino_ratio': round(sortino_ratio, 2),
            'max_drawdown_pct': round(max_drawdown_pct, 2),
            'expected_value': round(expected_value, 2),
            'avg_win': round(avg_win, 2),
            'avg_loss': round(abs(avg_loss), 2),
        }
    
    def reset(self):
        """Reset the engine for a new backtest"""
        self.trades = []
        self.equity_curve = []
        self.cash = self.initial_capital
        self.position = None
        self.account_balance = self.initial_capital
