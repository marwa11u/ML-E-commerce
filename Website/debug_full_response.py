#!/usr/bin/env python3
"""
Debug script to check full API response for detailed inconsistency analysis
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

def test_full_response():
    try:
        if not upload_csv_data():
            return
            
        url = "http://localhost:5000/api/enhanced-forecast"
        payload = {
            "product_name": "Binders",
            "months_ahead": 1
        }
        
        print("\n🔍 Getting full API response for Binders...")
        response = requests.post(url, json=payload)
        
        if response.status_code == 200:
            data = response.json()
            print("✅ Full API Response:")
            print(json.dumps(data, indent=2))
            
        else:
            print(f"❌ API Error: {response.status_code}")
            print(f"Response: {response.text}")
            
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_full_response()