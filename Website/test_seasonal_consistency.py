"""
Test for seasonal peak months consistency issue
Tests Labels product to identify where the redundant peak months are coming from
"""

import requests
import json
import sys

def test_labels_seasonal_consistency():
    """Test Labels forecast to find seasonal inconsistency"""
    
    print("🔍 Testing Labels Seasonal Consistency")
    print("="*50)
    
    try:
        # Get products first to trigger data loading
        print("📋 Loading products...")
        products_response = requests.get('http://localhost:5000/api/products')
        
        if products_response.status_code != 200:
            print(f"❌ Products endpoint failed: {products_response.status_code}")
            return False
            
        products_data = products_response.json()
        print(f"📊 Products response type: {type(products_data)}")
        
        # Handle different response formats
        if isinstance(products_data, list):
            available_products = [p.get('name', p) if isinstance(p, dict) else str(p) for p in products_data]
        elif isinstance(products_data, dict) and 'products' in products_data:
            available_products = [p['name'] for p in products_data['products']]
        else:
            available_products = []
            
        print(f"✅ Available products: {available_products}")
        
        if 'Labels' not in available_products:
            print("❌ Labels not found in available products")
            print("🔄 Trying forecast anyway...")
            # Don't return False, continue with test
            
        # Test Labels forecast
        print("\n🎯 Testing Labels forecast...")
        forecast_response = requests.post('http://localhost:5000/api/enhanced-forecast', 
                                       json={'product_name': 'Labels'},
                                       headers={'Content-Type': 'application/json'})
        
        if forecast_response.status_code != 200:
            print(f"❌ Forecast failed: {forecast_response.status_code}")
            print(f"Response: {forecast_response.text[:200]}")
            return False
            
        forecast_data = forecast_response.json()
        
        if 'explainableAI' not in forecast_data:
            print("❌ No explainable AI data found")
            return False
            
        ai_data = forecast_data['explainableAI']
        print(f"✅ Explainable AI keys: {list(ai_data.keys())}")
        
        # Check seasonal analysis
        if 'seasonal_analysis' in ai_data:
            seasonal = ai_data['seasonal_analysis']
            print(f"\n📊 SEASONAL ANALYSIS:")
            print(f"   Keys: {list(seasonal.keys())}")
            
            strongest_months = seasonal.get('strongest_months', [])
            peak_months = seasonal.get('peak_months', [])
            seasonal_impact = seasonal.get('seasonal_impact', '')
            
            print(f"   Strongest months: {strongest_months}")
            print(f"   Peak months (if any): {peak_months}")
            print(f"   Seasonal impact: {seasonal_impact[:100]}...")
            
            # Count mentions of specific months
            impact_text = seasonal_impact.lower()
            months_in_impact = []
            for month in ['july', 'september', 'november', 'december']:
                if month in impact_text:
                    months_in_impact.append(month)
            
            print(f"   Months mentioned in impact text: {months_in_impact}")
        
        # Check if there's Groq enhanced data
        if 'groq_enhanced' in ai_data and ai_data['groq_enhanced']:
            print(f"\n🤖 GROQ ENHANCED DATA:")
            groq_data = ai_data['groq_enhanced']
            print(f"   Groq keys: {list(groq_data.keys())}")
            
            # Check groq seasonal analysis
            if 'seasonal_analysis' in groq_data:
                groq_seasonal = groq_data['seasonal_analysis']
                print(f"   Groq seasonal keys: {list(groq_seasonal.keys())}")
                
                if 'peak_months' in groq_seasonal:
                    groq_peak_months = groq_seasonal['peak_months']
                    print(f"   Groq peak months: {groq_peak_months}")
                
                if 'seasonal_impact' in groq_seasonal:
                    groq_impact = groq_seasonal['seasonal_impact']
                    print(f"   Groq seasonal impact: {groq_impact[:100]}...")
            
            # Check other sections for month mentions
            for section_name, section_data in groq_data.items():
                if isinstance(section_data, dict):
                    for key, value in section_data.items():
                        if isinstance(value, str):
                            value_lower = value.lower()
                            months_found = []
                            for month in ['july', 'september', 'november', 'december']:
                                if month in value_lower:
                                    months_found.append(month)
                            if months_found:
                                print(f"   Found months in {section_name}.{key}: {months_found}")
                                print(f"     Text: {value[:100]}...")
        
        # Check main explanation for month mentions
        if 'main_explanation' in ai_data:
            print(f"\n📝 MAIN EXPLANATION:")
            main_explanation = ai_data['main_explanation']
            for i, line in enumerate(main_explanation):
                line_lower = line.lower()
                months_found = []
                for month in ['july', 'september', 'november', 'december', 'peak']:
                    if month in line_lower:
                        months_found.append(month)
                if months_found:
                    print(f"   Line {i}: {line}")
                    print(f"     Contains: {months_found}")
        
        print(f"\n✅ Labels seasonal consistency test completed!")
        return True
        
    except Exception as e:
        print(f"❌ Error during test: {e}")
        return False

if __name__ == "__main__":
    print("🧪 SEASONAL CONSISTENCY TEST")
    print("="*60)
    print("Testing for redundant peak months in Labels forecast")
    print("Looking for inconsistency between 2 months vs 4 months")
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
        print("Check the output above to identify where the redundant peak months are coming from")
    else:
        print(f"\n❌ TEST FAILED")
        sys.exit(1)