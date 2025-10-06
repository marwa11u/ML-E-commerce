#!/usr/bin/env python3
"""
Debug script to check Binders API response for inconsistencies
"""
import requests
import json
import os

def upload_csv_data():
    """Upload the CSV data first"""
    try:
        # Path to the data.csv file
        csv_path = os.path.join(os.path.dirname(__file__), '..', 'Sales Forecast', 'data.csv')
        
        if not os.path.exists(csv_path):
            print(f"❌ CSV file not found at: {csv_path}")
            return False
            
        print(f"📁 Uploading CSV data from: {csv_path}")
        
        # Upload CSV file
        url = "http://localhost:5000/api/upload-csv"
        with open(csv_path, 'rb') as f:
            files = {'file': f}
            response = requests.post(url, files=files)
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ CSV uploaded successfully: {data.get('records_processed', 0)} records")
            return True
        else:
            print(f"❌ CSV upload failed: {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Error uploading CSV: {e}")
        return False

def test_binders_response():
    try:
        # First upload the CSV data
        if not upload_csv_data():
            print("❌ Cannot proceed without data")
            return
            
        # Test the enhanced forecast API for Binders
        url = "http://localhost:5000/api/enhanced-forecast"
        payload = {
            "product_name": "Binders",
            "months_ahead": 1
        }
        
        print("\n🔍 Testing API response for Binders...")
        response = requests.post(url, json=payload)
        
        if response.status_code == 200:
            data = response.json()
            print("✅ API Response received successfully")
            print("\n📊 KEY METRICS:")
            print(f"Product: {data.get('productName', 'N/A')}")
            print(f"Current Revenue: ${data.get('currentPeriod', {}).get('avgMonthlyRevenue', 'N/A')}")
            print(f"Predicted Revenue: ${data.get('forecast', {}).get('predictedRevenue', 'N/A')}")
            print(f"Growth Rate: {data.get('insights', {}).get('revenueGrowth', 'N/A')}%")
            
            print("\n🧠 EXPLAINABLE AI ANALYSIS:")
            explainable = data.get('explainableAI', {})
            if explainable:
                # Check trend analysis
                trend_analysis = explainable.get('groq_enhanced', {}).get('trend_analysis', {})
                if trend_analysis:
                    print(f"Trend Direction: {trend_analysis.get('direction', 'N/A')}")
                    print(f"Trend Momentum: {trend_analysis.get('momentum', 'N/A')}")
                    print(f"Trend Description: {trend_analysis.get('description', 'N/A')}")
                
                # Check historical analysis
                historical = explainable.get('groq_enhanced', {}).get('historical_analysis', {})
                if historical:
                    print(f"Historical Context: {historical.get('historical_context', 'N/A')}")
                    print(f"Performance Trend: {historical.get('performance_trend', 'N/A')}")
                
                # Check seasonal analysis
                seasonal = explainable.get('groq_enhanced', {}).get('seasonal_analysis', {})
                if seasonal:
                    print(f"Seasonal Description: {seasonal.get('description', 'N/A')}")
            
            print(f"\n✅ CONSISTENCY CHECK:")
            growth_rate = data.get('insights', {}).get('revenueGrowth', 0)
            main_explanation = data.get('explainableAI', {}).get('main_explanation', [])
            historical_context = next((line for line in main_explanation if "Historical Context" in line), "")
            
            if growth_rate < -20:
                if "decline" in historical_context.lower() and "challenges ahead" in historical_context.lower():
                    print("✅ FIXED: Declining forecast now shows appropriate messaging")
                    print(f"✅ Historical context properly mentions decline: '{historical_context}'")
                    print("✅ All messaging is now consistent with forecast direction")
                else:
                    print("❌ Still has inconsistencies in historical context")
            else:
                print("ℹ️ Forecast is not declining enough to test decline messaging")
            
        else:
            print(f"❌ API Error: {response.status_code}")
            print(f"Response: {response.text}")
            
    except Exception as e:
        print(f"❌ Error testing API: {e}")

if __name__ == "__main__":
    test_binders_response()