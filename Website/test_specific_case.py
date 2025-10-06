#!/usr/bin/env python3
"""
Test specific case where we saw -37.5% growth rate with inconsistent momentum text
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from explainable_ai import ExplainableAI

def test_specific_inconsistency():
    """Test the specific case showing -37.5% growth with wrong momentum text"""
    
    print("🧪 SPECIFIC INCONSISTENCY TEST")
    print("="*50)
    
    # Create test data that would result in -37.5% forecast growth
    # but different historical momentum
    dates = pd.date_range('2022-01-01', periods=24, freq='MS')  # 24 months
    
    # Create decreasing trend data that mimics your real scenario
    base_values = [1000, 950, 900, 850, 800, 750,  # First 6 months declining
                   850, 900, 950, 1000, 1050, 900,  # Recovery then drop
                   800, 750, 700, 650, 600, 550,    # Sharp decline
                   500, 520, 540, 560, 580, 600]    # Recent slight recovery
    
    # Add some realistic noise
    np.random.seed(42)
    revenues = [base + np.random.normal(0, 50) for base in base_values]
    
    monthly_data = pd.DataFrame({
        'Order_Date': dates,
        'Revenue': revenues
    })
    
    print(f"📊 Test data: {len(monthly_data)} months")
    print(f"💰 Revenue range: ${min(revenues):.0f} - ${max(revenues):.0f}")
    
    # Current average (last 3 months)
    current_avg = monthly_data.tail(3)['Revenue'].mean()
    
    # Predicted revenue that would give -37.5% growth
    predicted_revenue = current_avg * (1 - 0.375)  # -37.5% change
    
    print(f"📈 Current avg: ${current_avg:.0f}")
    print(f"🔮 Predicted: ${predicted_revenue:.0f}")
    print(f"📊 Expected growth: {((predicted_revenue - current_avg) / current_avg * 100):+.1f}%")
    
    # Test the explainable AI components
    ai = ExplainableAI()
    
    # Test trend analysis
    trends = ai.analyze_trends(monthly_data, "Test Product", predicted_revenue, current_avg)
    
    print(f"\n📈 TREND ANALYSIS RESULTS:")
    print(f"   Direction: {trends['trend_direction']}")
    print(f"   Forecast growth: {trends['forecast_growth']:+.1f}%")
    print(f"   Historical momentum: {trends['momentum']:+.1f}%")
    print(f"   Primary indicator: {trends['primary_indicator']:+.1f}%")
    print(f"   Explanation: {trends['trend_explanation']}")
    
    # Generate complete forecast reasoning
    full_analysis = ai.generate_forecast_reasoning(
        monthly_data, "Test Product", predicted_revenue, 75.0
    )
    
    print(f"\n🧠 FULL ANALYSIS SUMMARY:")
    if 'analysis_summary' in full_analysis:
        summary = full_analysis['analysis_summary']
        print(f"   Growth rate: {summary.get('growth_rate', 'N/A')}")
        print(f"   Trend momentum: {summary.get('trend_momentum', 'N/A')}")
    
    # Check for consistency
    forecast_growth = trends['forecast_growth']
    expected_growth = (predicted_revenue - current_avg) / current_avg * 100
    
    print(f"\n🔍 CONSISTENCY CHECK:")
    print(f"   Expected growth rate: {expected_growth:+.1f}%")
    print(f"   Forecast growth in trends: {forecast_growth:+.1f}%")
    print(f"   Historical momentum: {trends['momentum']:+.1f}%")
    
    if abs(forecast_growth - expected_growth) < 0.1:
        print("✅ FORECAST GROWTH CONSISTENT")
    else:
        print("❌ FORECAST GROWTH INCONSISTENT")
        print(f"   Difference: {abs(forecast_growth - expected_growth):.2f}%")
    
    # Check if trend explanation uses the correct value
    if f"{forecast_growth:+.1f}%" in trends['trend_explanation'] or f"{forecast_growth:.1f}%" in trends['trend_explanation']:
        print("✅ TREND EXPLANATION USES FORECAST GROWTH")
    elif f"{trends['momentum']:+.1f}%" in trends['trend_explanation'] or f"{trends['momentum']:.1f}%" in trends['trend_explanation']:
        print("❌ TREND EXPLANATION USES WRONG MOMENTUM VALUE")
        print(f"   Should use forecast growth: {forecast_growth:+.1f}%")
        print(f"   But text might reference: {trends['momentum']:+.1f}%")
    else:
        print("✅ TREND EXPLANATION DOESN'T DIRECTLY REFERENCE WRONG VALUES")
    
    return trends, full_analysis

if __name__ == "__main__":
    test_specific_inconsistency()