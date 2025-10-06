#!/usr/bin/env python3
"""
Debug script to check Labels API response for inconsistencies
"""
import requests
import json
import os

def upload_csv_data():
    """Upload the CSV data first"""
    try:
        csv_path = os.path.join(os.path.dirname(__file__), '..', 'Sales Forecast', 'data.csv')
        
        if not os.path.exists(csv_path):
            print(f"❌ CSV file not found at: {csv_path}")
            return False
            
        print(f"📁 Uploading CSV data from: {csv_path}")
        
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
            return False
            
    except Exception as e:
        print(f"❌ Error uploading CSV: {e}")
        return False

def test_labels_response():
    try:
        if not upload_csv_data():
            return
            
        url = "http://localhost:5000/api/enhanced-forecast"
        payload = {
            "product_name": "Labels",
            "months_ahead": 1
        }
        
        print("\n🔍 Getting full API response for Labels...")
        response = requests.post(url, json=payload)
        
        if response.status_code == 200:
            data = response.json()
            print("✅ Full API Response:")
            print(json.dumps(data, indent=2))
            
            # Extract key inconsistencies
            print("\n🔍 INCONSISTENCY ANALYSIS:")
            growth_rate = data.get('insights', {}).get('revenueGrowth', 0)
            print(f"Growth Rate: {growth_rate:.1f}%")
            
            explainable = data.get('explainableAI', {})
            if explainable:
                main_explanation = explainable.get('main_explanation', [])
                for line in main_explanation:
                    if "Historical Context" in line:
                        print(f"Historical Context: {line}")
                    if "Seasonal Impact" in line:
                        print(f"Seasonal Impact: {line}")
                
                groq_enhanced = explainable.get('groq_enhanced', {})
                if groq_enhanced:
                    seasonal = groq_enhanced.get('seasonal_analysis', {})
                    if seasonal:
                        print(f"Peak months: {seasonal.get('peak_months', [])}")
                        print(f"Seasonal impact: {seasonal.get('seasonal_impact', '')}")
            
        else:
            print(f"❌ API Error: {response.status_code}")
            print(f"Response: {response.text}")
            
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_labels_response()