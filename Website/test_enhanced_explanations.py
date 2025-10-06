"""
Quick test to show the enhanced explainable AI output
"""

import requests
import json

def test_enhanced_explanations():
    """Test the enhanced explanations"""
    print("🧪 Testing Enhanced Business Explanations")
    print("="*50)
    
    try:
        # Test Labels forecast
        response = requests.post('http://localhost:5000/api/enhanced-forecast', 
                               json={'product_name': 'Labels'},
                               headers={'Content-Type': 'application/json'})
        
        if response.status_code == 200:
            data = response.json()
            ai_data = data.get('explainableAI', {})
            
            if 'groq_enhanced' in ai_data and ai_data['groq_enhanced']:
                groq = ai_data['groq_enhanced']
                
                print("📊 ENHANCED BUSINESS EXPLANATIONS:")
                print("="*40)
                
                # Seasonal Analysis
                if 'seasonal_analysis' in groq:
                    seasonal = groq['seasonal_analysis']
                    print("🌊 SEASONAL IMPACT:")
                    print(f"   {seasonal.get('seasonal_impact', 'N/A')}")
                    print(f"   Additional insight: {seasonal.get('additional_insights', 'N/A')}")
                    print()
                
                # Trend Analysis  
                if 'trend_analysis' in groq:
                    trend = groq['trend_analysis']
                    print("📈 MARKET TRENDS:")
                    print(f"   {trend.get('trend_explanation', 'N/A')}")
                    print(f"   Action needed: {trend.get('trend_insights', 'N/A')}")
                    print()
                
                # Volatility Analysis
                if 'volatility_analysis' in groq:
                    vol = groq['volatility_analysis']
                    print("📊 MARKET STABILITY:")
                    print(f"   {vol.get('volatility_explanation', 'N/A')}")
                    print(f"   Recent trend: {vol.get('stability_trend', 'N/A')}")
                    print(f"   Risk management: {vol.get('risk_insight', 'N/A')}")
                    print()
                
                # Historical Analysis
                if 'historical_analysis' in groq:
                    hist = groq['historical_analysis']
                    print("🕒 HISTORICAL CONTEXT:")
                    print(f"   {hist.get('historical_context', 'N/A')}")
                    print(f"   Performance trend: {hist.get('performance_trend', 'N/A')}")
                    print()
                
                print("✅ Enhanced explanations are now more detailed and actionable!")
                
            else:
                print("❌ No Groq enhanced data found")
        else:
            print(f"❌ Request failed: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_enhanced_explanations()