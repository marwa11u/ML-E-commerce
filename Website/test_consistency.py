import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# Test the updated explainable AI
try:
    from explainable_ai import ExplainableAI
    
    # Create sample data
    dates = pd.date_range('2023-01-01', '2023-12-01', freq='MS')
    revenues = [1000, 1100, 950, 1200, 1150, 1300, 1400, 1250, 1350, 1500, 1600, 1450]
    
    test_data = pd.DataFrame({
        'Order_Date': dates,
        'Revenue': revenues,
        'Quantity': [r//50 for r in revenues]
    })
    
    # Test the analyzer
    explainer = ExplainableAI()
    
    # Test with consistent parameters
    predicted_revenue = 1520
    current_avg = np.mean(revenues[-3:])  # Last 3 months
    growth_rate = (predicted_revenue - current_avg) / current_avg * 100
    
    print('🧪 CONSISTENCY TEST')
    print('='*40)
    print(f'Current avg: ${current_avg:,.0f}')
    print(f'Predicted: ${predicted_revenue:,.0f}')
    print(f'Expected growth: {growth_rate:+.1f}%')
    print()
    
    # Test trend analysis
    trends = explainer.analyze_trends(test_data, 'Test Product', predicted_revenue, current_avg)
    
    print('📈 TREND ANALYSIS:')
    print(f'Direction: {trends["trend_direction"]}')
    print(f'Forecast growth: {trends["forecast_growth"]:+.1f}%')
    print(f'Primary indicator: {trends["primary_indicator"]:+.1f}%')
    print(f'Explanation: {trends["trend_explanation"]}')
    
    # Check consistency
    if abs(trends['forecast_growth'] - growth_rate) < 0.1:
        print()
        print('✅ CONSISTENCY CHECK PASSED!')
        print('🎯 Growth rates are now aligned across all components')
    else:
        print()
        print('❌ CONSISTENCY CHECK FAILED!')
        print(f'Expected: {growth_rate:+.1f}%, Got: {trends["forecast_growth"]:+.1f}%')
        
except Exception as e:
    print(f'❌ Error: {e}')
    import traceback
    traceback.print_exc()