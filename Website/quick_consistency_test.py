#!/usr/bin/env python3
"""
Quick Consistency Test for Representative Products
Tests just 5 key products for faster results
"""

import requests
import json
import pandas as pd
import numpy as np
import sys
import os
from datetime import datetime
import time

# Add parent directory to path
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.join(current_dir, '..', 'Sales Forecast')
sys.path.append(parent_dir)

# Import preprocessing function
from api_server import preprocess_uploaded_data

API_BASE_URL = "http://localhost:5000/api"

def test_product_consistency(product_name):
    """Test consistency for a single product"""
    print(f"\n🔍 Testing {product_name}...")
    
    try:
        # Make API request
        response = requests.post(
            f"{API_BASE_URL}/enhanced-forecast",
            json={
                'product_name': product_name,
                'months_ahead': 1
            },
            timeout=30
        )
        
        if response.status_code != 200:
            print(f"   ❌ API Error: {response.status_code}")
            if response.headers.get('content-type', '').startswith('application/json'):
                error_info = response.json()
                print(f"      {error_info.get('error', 'Unknown error')}")
            return False
        
        forecast_data = response.json()
        
        # Extract key data
        predicted_revenue = forecast_data['forecast']['predictedRevenue']
        current_revenue = forecast_data['currentPeriod']['avgMonthlyRevenue']
        explainable_ai = forecast_data.get('explainableAI', {})
        
        if not explainable_ai or explainable_ai.get('error'):
            print(f"   ❌ Explainable AI not available")
            return False
        
        # Calculate forecast direction and growth
        growth_rate = ((predicted_revenue - current_revenue) / current_revenue * 100) if current_revenue > 0 else 0
        forecast_direction = 'increasing' if growth_rate > 1 else 'decreasing' if growth_rate < -1 else 'stable'
        
        print(f"   📊 Forecast: ${predicted_revenue:.2f} (Current: ${current_revenue:.2f})")
        print(f"   📈 Growth: {growth_rate:.1f}% ({forecast_direction})")
        
        # Test consistency
        consistency_issues = []
        
        # 1. Test main explanation consistency
        main_explanation_list = explainable_ai.get('main_explanation', [])
        if isinstance(main_explanation_list, list):
            main_explanation = ' '.join(str(item) for item in main_explanation_list)
        else:
            main_explanation = str(main_explanation_list)
        
        # Check for forecast-aware messaging
        positive_words = ['strong', 'excellent', 'growing', 'increased', 'higher', 'growth', 'rise', 'boost']
        negative_words = ['decline', 'decreased', 'lower', 'drop', 'fall', 'reduction', 'weak']
        
        main_has_positive = any(word in main_explanation.lower() for word in positive_words)
        main_has_negative = any(word in main_explanation.lower() for word in negative_words)
        
        # 2. Check groq_enhanced section consistency  
        groq_enhanced = explainable_ai.get('groq_enhanced', '')
        if isinstance(groq_enhanced, dict):
            groq_enhanced = str(groq_enhanced)
        groq_has_positive = any(word in groq_enhanced.lower() for word in positive_words)
        groq_has_negative = any(word in groq_enhanced.lower() for word in negative_words)
        
        # 3. Validate messaging against forecast direction
        if forecast_direction == 'decreasing' and growth_rate < -5:  # Significant decline
            if main_has_positive and not main_has_negative:
                consistency_issues.append(f"Main explanation shows positive language despite {growth_rate:.1f}% decline")
            if groq_has_positive and not groq_has_negative:
                consistency_issues.append(f"Groq explanation shows positive language despite {growth_rate:.1f}% decline")
        
        elif forecast_direction == 'increasing' and growth_rate > 5:  # Significant growth
            if main_has_negative and not main_has_positive:
                consistency_issues.append(f"Main explanation shows negative language despite {growth_rate:.1f}% growth")
            if groq_has_negative and not groq_has_positive:
                consistency_issues.append(f"Groq explanation shows negative language despite {growth_rate:.1f}% growth")
        
        # Calculate consistency score
        total_tests = 3  # Simplified test count
        passed_tests = total_tests - len(consistency_issues)
        consistency_score = (passed_tests / total_tests) * 100
        
        # Show results
        if len(consistency_issues) == 0:
            print(f"   ✅ All consistency tests passed! (Score: {consistency_score:.0f}%)")
            return True
        else:
            print(f"   ❌ Found {len(consistency_issues)} consistency issues (Score: {consistency_score:.0f}%):")
            for issue in consistency_issues:
                print(f"      • {issue}")
            
            # Show some context for debugging
            print(f"   📝 Main explanation preview: {main_explanation[:100]}...")
            print(f"   📝 Groq enhanced preview: {str(groq_enhanced)[:100]}...")
            return False
            
    except Exception as e:
        print(f"   ❌ Error testing {product_name}: {e}")
        return False

def main():
    print("🚀 Quick Consistency Test for Representative Products")
    print("=" * 70)
    
    # Check API health
    try:
        response = requests.get(f"{API_BASE_URL}/health", timeout=10)
        if response.status_code == 200:
            print("✅ API server is healthy and running")
        else:
            print(f"❌ API server returned status: {response.status_code}")
            return
    except:
        print("❌ Cannot connect to API server")
        return
    
    # Test representative products
    test_products = ['Labels', 'Binders', 'Art', 'Accessories', 'Chairs']
    print(f"\n🧪 Testing {len(test_products)} representative products...")
    
    passed = 0
    failed = 0
    
    for product in test_products:
        if test_product_consistency(product):
            passed += 1
        else:
            failed += 1
        time.sleep(1)  # Small delay
    
    print(f"\n{'='*70}")
    print("🎯 QUICK TEST RESULTS")
    print(f"{'='*70}")
    print(f"📊 Total Products Tested: {len(test_products)}")
    print(f"✅ Passed: {passed} ({(passed/len(test_products))*100:.1f}%)")
    print(f"❌ Failed: {failed} ({(failed/len(test_products))*100:.1f}%)")
    
    if passed == len(test_products):
        print(f"\n🎉 PERFECT! All {len(test_products)} products show perfect consistency!")
        print("✨ System is ready for full testing of all 17 products!")
    else:
        print(f"\n⚠️ Issues found in {failed} products - review output above")

if __name__ == "__main__":
    main()