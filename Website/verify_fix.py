#!/usr/bin/env python3
"""
Quick test to verify the consistency fix is working
"""

# Test direct import to bypass any caching
import sys
import importlib

# Force reload the module
if 'explainable_ai' in sys.modules:
    importlib.reload(sys.modules['explainable_ai'])

from explainable_ai import ExplainableAI
import pandas as pd
import numpy as np
from datetime import datetime

def test_consistency_fix():
    print("🔧 TESTING CONSISTENCY FIX")
    print("="*40)
    
    # Create test data that matches your scenario
    dates = pd.date_range('2022-01-01', periods=48, freq='MS')
    revenues = np.random.normal(467, 50, 48)  # Around your current avg
    
    monthly_data = pd.DataFrame({
        'Order_Date': dates,
        'Revenue': revenues
    })
    
    # Your exact values from screenshot
    current_avg = 467  # Calculated from $292 / 0.625 = $467 original
    predicted_revenue = 292  # From your screenshot
    expected_growth = (predicted_revenue - current_avg) / current_avg * 100
    
    # Force the test data to match your scenario
    monthly_data.loc[monthly_data.index[-3:], 'Revenue'] = [current_avg, current_avg, current_avg]
    
    print(f"Expected growth rate: {expected_growth:.1f}%")
    
    # Generate analysis
    ai = ExplainableAI()
    result = ai.generate_forecast_reasoning(monthly_data, "Test Product", predicted_revenue, 75.0)
    
    # Check if analysis_summary has the correct trend_momentum
    if 'analysis_summary' in result:
        trend_momentum = result['analysis_summary'].get('trend_momentum', 'N/A')
        print(f"Trend momentum in analysis: {trend_momentum}")
        
        if f"{expected_growth:.1f}%" in trend_momentum:
            print("✅ SUCCESS: Trend momentum now uses correct forecast growth!")
            return True
        else:
            print(f"❌ FAILED: Expected {expected_growth:.1f}% but got {trend_momentum}")
            return False
    else:
        print("❌ FAILED: No analysis_summary generated")
        return False

if __name__ == "__main__":
    success = test_consistency_fix()
    if success:
        print("\n🎯 CONSISTENCY FIX VERIFIED - The API should now show correct values!")
    else:
        print("\n❌ FIX NOT WORKING - Need to investigate further")