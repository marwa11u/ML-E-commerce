#!/usr/bin/env python3
"""
Debug the real inconsistency issue with -37.5% vs -0.3%
"""
from explainable_ai import ExplainableAI
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

def debug_real_inconsistency():
    print('🔍 DEBUGGING THE REAL INCONSISTENCY')
    print('='*50)
    
    # Test with values that would create -37.5% vs -0.3% discrepancy
    current_revenue = 467  # Approximate from $292 with -37.5% = $467 original
    predicted_revenue = 292  # From your screenshot
    
    growth_rate = (predicted_revenue - current_revenue) / current_revenue * 100
    print(f'Expected growth calculation: ({predicted_revenue} - {current_revenue}) / {current_revenue} * 100 = {growth_rate:.1f}%')
    
    # Create test monthly data that might produce -0.3% momentum
    dates = pd.date_range('2022-01-01', periods=48, freq='MS')
    np.random.seed(123)
    revenues = np.random.normal(450, 50, 48)
    
    # Set up scenario where last 3 months avg ~467 but recent momentum is tiny
    revenues[-9:-6] = [468, 469, 470]  # Previous 3 months (avg ~469)
    revenues[-6:-3] = [467, 468, 469]  # Middle 3 months (avg ~468)  
    revenues[-3:] = [467, 467, 467]    # Last 3 months (avg 467)
    
    # This should create minimal momentum but big forecast drop
    
    monthly_data = pd.DataFrame({
        'Order_Date': dates,
        'Revenue': revenues
    })
    
    print(f'Last 6 months: {revenues[-6:]}')
    last_3m = monthly_data.tail(3)['Revenue'].mean()
    prev_3m = monthly_data.iloc[-6:-3]['Revenue'].mean()
    momentum = (last_3m - prev_3m) / prev_3m * 100
    
    print(f'Historical momentum calc: ({last_3m:.1f} - {prev_3m:.1f}) / {prev_3m:.1f} * 100 = {momentum:.1f}%')
    
    ai = ExplainableAI()
    trends = ai.analyze_trends(monthly_data, 'Test Product', predicted_revenue, current_revenue)
    
    print(f'\n📊 TREND ANALYSIS:')
    print(f'   Forecast growth: {trends["forecast_growth"]:.1f}%')
    print(f'   Historical momentum: {trends["momentum"]:.1f}%')
    print(f'   Primary indicator: {trends["primary_indicator"]:.1f}%')
    print(f'   Trend explanation: {trends["trend_explanation"][:150]}...')
    
    # Generate full analysis to see what gets used in final output
    full_analysis = ai.generate_forecast_reasoning(monthly_data, 'Test Product', predicted_revenue, 75.0)
    
    if 'analysis_summary' in full_analysis:
        summary = full_analysis['analysis_summary']
        print(f'\n🧠 FULL ANALYSIS SUMMARY:')
        print(f'   Growth rate: {summary.get("growth_rate", "N/A")}')
        print(f'   Trend momentum: {summary.get("trend_momentum", "N/A")}')
        
        if 'trend_momentum' in summary:
            momentum_text = summary['trend_momentum']
            if '-0.3%' in momentum_text:
                print('❌ FOUND THE BUG: trend_momentum still shows -0.3%!')
            elif '-37.5%' in momentum_text:
                print('✅ FIXED: trend_momentum now shows -37.5%')
    
    return trends, full_analysis

if __name__ == "__main__":
    debug_real_inconsistency()