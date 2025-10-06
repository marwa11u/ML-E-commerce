#!/usr/bin/env python3
"""
Debug script to check what the API is actually returning
"""
import requests
import json

def test_api_response():
    try:
        # Test the enhanced forecast API
        url = "http://localhost:5000/api/enhanced-forecast"
        payload = {
            "product_name": "Labels",
            "months_ahead": 1
        }
        
        print("🔍 Testing API response for Labels...")
        response = requests.post(url, json=payload)
        
        if response.status_code == 200:
            data = response.json()
            print("✅ API Response received successfully")
            print("\n📊 KEY METRICS:")
            print(f"Product: {data.get('productName', 'N/A')}")
            print(f"Current Revenue: ${data.get('currentPeriod', {}).get('avgMonthlyRevenue', 'N/A')}")
            print(f"Predicted Revenue: ${data.get('forecast', {}).get('predictedRevenue', 'N/A')}")
            
            # Check growth rate in multiple locations
            print("\n🔍 GROWTH RATE ANALYSIS:")
            
            # Location 1: forecast.revenueGrowth
            forecast_growth = data.get('forecast', {}).get('revenueGrowth')
            print(f"1. forecast.revenueGrowth: {forecast_growth}")
            
            # Location 2: insights.revenueGrowth  
            insights_growth = data.get('insights', {}).get('revenueGrowth')
            print(f"2. insights.revenueGrowth: {insights_growth}")
            
            # Location 3: Calculate manually
            current = data.get('currentPeriod', {}).get('avgMonthlyRevenue', 0)
            predicted = data.get('forecast', {}).get('predictedRevenue', 0)
            if current > 0:
                manual_growth = ((predicted - current) / current) * 100
                print(f"3. Manual calculation: {manual_growth:.1f}%")
            
            # Location 4: Check explainable AI
            explainable = data.get('explainableAI', {})
            if explainable:
                print(f"4. Explainable AI available: {bool(explainable)}")
                
                # Check if explainable AI has trend analysis
                trend_analysis = explainable.get('trend_analysis', {})
                if trend_analysis:
                    momentum = trend_analysis.get('momentum', 'N/A')
                    print(f"5. Trend analysis momentum: {momentum}")
            
            print("\n📋 FULL API RESPONSE (first 1000 chars):")
            print(json.dumps(data, indent=2)[:1000] + "...")
            
        else:
            print(f"❌ API Error: {response.status_code}")
            print(f"Response: {response.text}")
            
    except Exception as e:
        print(f"❌ Error testing API: {e}")

if __name__ == "__main__":
    test_api_response()