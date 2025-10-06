"""
Direct test for seasonal consistency using CSV upload
Tests Labels product to identify where the redundant peak months are coming from
"""

import requests
import json
import sys
import os

def upload_csv_data():
    """Upload the CSV data to the API"""
    print("📤 Uploading CSV data...")
    
    csv_file_path = os.path.join('..', 'Sales Forecast', 'data.csv')
    
    if not os.path.exists(csv_file_path):
        print(f"❌ CSV file not found at: {csv_file_path}")
        return False
    
    try:
        with open(csv_file_path, 'rb') as f:
            files = {'file': ('data.csv', f, 'text/csv')}
            response = requests.post('http://localhost:5000/api/upload-csv', files=files)
        
        if response.status_code == 200:
            print("✅ CSV uploaded successfully")
            return True
        else:
            print(f"❌ CSV upload failed: {response.status_code}")
            print(f"Response: {response.text[:200]}")
            return False
            
    except Exception as e:
        print(f"❌ Error uploading CSV: {e}")
        return False

def test_labels_seasonal_consistency():
    """Test Labels forecast to find seasonal inconsistency"""
    
    print("🔍 Testing Labels Seasonal Consistency")
    print("="*50)
    
    try:
        # Upload CSV data first
        if not upload_csv_data():
            return False
        
        # Get products after upload
        print("\n📋 Getting available products...")
        products_response = requests.get('http://localhost:5000/api/products')
        
        if products_response.status_code == 200:
            products_data = products_response.json()
            if isinstance(products_data, list):
                available_products = [p.get('name', str(p)) if isinstance(p, dict) else str(p) for p in products_data]
            elif isinstance(products_data, dict) and 'products' in products_data:
                available_products = [p['name'] for p in products_data['products']]
            else:
                available_products = []
            print(f"✅ Available products: {available_products[:10]}...")  # Show first 10
        else:
            print(f"⚠️ Products endpoint issue: {products_response.status_code}")
            available_products = []
            
        # Test Labels forecast
        print("\n🎯 Testing Labels forecast...")
        forecast_response = requests.post('http://localhost:5000/api/enhanced-forecast', 
                                       json={'product_name': 'Labels'},
                                       headers={'Content-Type': 'application/json'})
        
        if forecast_response.status_code != 200:
            print(f"❌ Forecast failed: {forecast_response.status_code}")
            print(f"Response: {forecast_response.text[:300]}")
            return False
            
        forecast_data = forecast_response.json()
        
        if 'explainableAI' not in forecast_data:
            print("❌ No explainable AI data found")
            print(f"Response keys: {list(forecast_data.keys())}")
            return False
            
        ai_data = forecast_data['explainableAI']
        print(f"✅ Explainable AI keys: {list(ai_data.keys())}")
        
        print(f"\n🔍 INCONSISTENCY ANALYSIS:")
        print("="*40)
        
        # Check seasonal analysis
        if 'seasonal_analysis' in ai_data:
            seasonal = ai_data['seasonal_analysis']
            print(f"📊 SEASONAL ANALYSIS (Base):")
            
            strongest_months = seasonal.get('strongest_months', [])
            peak_months = seasonal.get('peak_months', [])
            seasonal_impact = seasonal.get('seasonal_impact', '')
            
            print(f"   Strongest months: {strongest_months}")
            print(f"   Peak months field: {peak_months}")
            print(f"   Seasonal impact: {seasonal_impact[:150]}...")
            
            # Extract months from strongest_months
            if strongest_months:
                top_2_months = [month for month, _ in strongest_months[:2]]
                all_strong_months = [month for month, _ in strongest_months]
                print(f"   📍 TOP 2 strongest: {top_2_months}")
                print(f"   📍 ALL strongest: {all_strong_months}")
        
        # Check Groq enhanced data
        if 'groq_enhanced' in ai_data and ai_data['groq_enhanced']:
            print(f"\n🤖 GROQ ENHANCED DATA:")
            groq_data = ai_data['groq_enhanced']
            
            # Check groq seasonal analysis
            if 'seasonal_analysis' in groq_data:
                groq_seasonal = groq_data['seasonal_analysis']
                print(f"   📊 Groq seasonal keys: {list(groq_seasonal.keys())}")
                
                if 'peak_months' in groq_seasonal:
                    groq_peak_months = groq_seasonal['peak_months']
                    print(f"   📍 Groq peak months: {groq_peak_months}")
                
                if 'seasonal_impact' in groq_seasonal:
                    groq_impact = groq_seasonal['seasonal_impact']
                    print(f"   📝 Groq impact: {groq_impact[:100]}...")
            
            # Look for additional month mentions in other sections
            month_mentions = {}
            for section_name, section_data in groq_data.items():
                if isinstance(section_data, dict):
                    for key, value in section_data.items():
                        if isinstance(value, str):
                            value_lower = value.lower()
                            found_months = []
                            for month in ['january', 'february', 'march', 'april', 'may', 'june',
                                        'july', 'august', 'september', 'october', 'november', 'december']:
                                if month in value_lower:
                                    found_months.append(month)
                            if found_months:
                                month_mentions[f"{section_name}.{key}"] = {
                                    'months': found_months,
                                    'text': value[:100] + "..."
                                }
            
            if month_mentions:
                print(f"\n📍 MONTH MENTIONS IN GROQ DATA:")
                for location, info in month_mentions.items():
                    print(f"   {location}: {info['months']}")
                    print(f"     Text: {info['text']}")
        
        print(f"\n✅ Seasonal consistency analysis completed!")
        print(f"\n🎯 SUMMARY:")
        print("Look for discrepancies between:")
        print("1. Seasonal analysis strongest_months (should show top 2)")
        print("2. Groq seasonal peak_months (should match top 2)")
        print("3. Any other month mentions that show 4 months instead of 2")
        
        return True
        
    except Exception as e:
        print(f"❌ Error during test: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("🧪 DIRECT SEASONAL CONSISTENCY TEST")
    print("="*60)
    print("Testing for redundant peak months in Labels forecast")
    print("Will upload CSV data and run forecast analysis")
    print()
    
    # Test the API server
    try:
        health_response = requests.get('http://localhost:5000/api/health')
        if health_response.status_code == 200:
            print("✅ API server is running")
        else:
            print("❌ API server not responding correctly")
            sys.exit(1)
    except Exception as e:
        print(f"❌ Cannot connect to API server: {e}")
        print("Please start the API server with: python api_server.py")
        sys.exit(1)
    
    # Run the test
    success = test_labels_seasonal_consistency()
    
    if success:
        print(f"\n🎯 ANALYSIS COMPLETE")
        print("Check the output above to identify where the redundant peak months are coming from.")
        print("The issue should be visible in the comparison between different sections.")
    else:
        print(f"\n❌ TEST FAILED")
        sys.exit(1)