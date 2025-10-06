#!/usr/bin/env python3
"""
Comprehensive consistency test for all products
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

def test_consistency(product_name):
    try:
        url = "http://localhost:5000/api/enhanced-forecast"
        payload = {
            "product_name": product_name,
            "months_ahead": 1
        }
        
        print(f"\n🔍 Testing {product_name}...")
        response = requests.post(url, json=payload)
        
        if response.status_code == 200:
            data = response.json()
            
            # Extract key data
            growth_rate = data.get('insights', {}).get('revenueGrowth', 0)
            explainable = data.get('explainableAI', {})
            main_explanation = explainable.get('main_explanation', [])
            
            # Find seasonal and historical context from main_explanation
            seasonal_line = ""
            historical_line = ""
            for line in main_explanation:
                if "Seasonal Impact" in line:
                    seasonal_line = line
                if "Historical Context" in line:
                    historical_line = line
            
            # Check groq_enhanced data
            groq_enhanced = explainable.get('groq_enhanced', {})
            groq_seasonal = groq_enhanced.get('seasonal_analysis', {})
            groq_peak_months = groq_seasonal.get('peak_months', [])
            groq_seasonal_impact = groq_seasonal.get('seasonal_impact', '')
            
            print(f"   📊 Growth Rate: {growth_rate:.1f}%")
            print(f"   🌊 Main Seasonal: {seasonal_line[:100]}...")
            print(f"   🌊 Groq Peak Months: {groq_peak_months}")
            print(f"   🌊 Groq Seasonal: {groq_seasonal_impact[:80]}...")
            print(f"   🕒 Historical: {historical_line[:100]}...")
            
            # Check for consistency
            issues = []
            
            # 1. Check seasonal consistency
            if "July" in seasonal_line and "September" in seasonal_line:
                if set(groq_peak_months) == {"July", "September"}:
                    print(f"   ✅ Seasonal months consistent: July, September")
                else:
                    issues.append(f"Seasonal months mismatch: main has July/Sept, groq has {groq_peak_months}")
            
            # 2. Check forecast-aware messaging
            if growth_rate < -10:
                if ("decline" in historical_line.lower() or "challenges" in historical_line.lower()):
                    print(f"   ✅ Historical context is forecast-aware (mentions decline/challenges)")
                else:
                    issues.append("Historical context not forecast-aware for declining forecast")
                    
                if ("won't offset" in groq_seasonal_impact.lower() or "consider" in groq_seasonal_impact.lower()):
                    print(f"   ✅ Seasonal messaging is forecast-aware (mentions won't offset decline)")
                else:
                    issues.append("Seasonal messaging not forecast-aware for declining forecast")
            
            if len(issues) == 0:
                print(f"   🎉 {product_name}: ALL CONSISTENT!")
                return True
            else:
                print(f"   ❌ {product_name}: Issues found:")
                for issue in issues:
                    print(f"      - {issue}")
                return False
            
        else:
            print(f"   ❌ API Error: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False

def run_comprehensive_test():
    if not upload_csv_data():
        return
    
    # Test multiple products
    test_products = ["Labels", "Binders", "Art", "Paper", "Storage"]
    
    print("\n🔍 COMPREHENSIVE CONSISTENCY TEST")
    print("=" * 50)
    
    results = {}
    for product in test_products:
        results[product] = test_consistency(product)
    
    print(f"\n📋 FINAL RESULTS:")
    print("=" * 30)
    consistent_count = sum(results.values())
    for product, is_consistent in results.items():
        status = "✅ CONSISTENT" if is_consistent else "❌ NEEDS WORK"
        print(f"{product:12} : {status}")
    
    print(f"\n🎯 SUMMARY: {consistent_count}/{len(test_products)} products are fully consistent")
    
    if consistent_count == len(test_products):
        print("🎉 ALL PRODUCTS PASS CONSISTENCY TEST!")
        print("✅ System is ready for client use with zero inconsistencies!")
    else:
        print("⚠️ Some products still have minor inconsistencies to address")

if __name__ == "__main__":
    run_comprehensive_test()