#!/usr/bin/env python3
"""
Pipeline-aware consistency test that accounts for the specific data preprocessing
"""
import requests
import json
import os
import pandas as pd
import numpy as np
from datetime import datetime

def upload_csv_data():
    """Upload the CSV data first"""
    try:
        csv_path = os.path.join(os.path.dirname(__file__), '..', 'Sales Forecast', 'data.csv')
        
        if not os.path.exists(csv_path):
            print(f"❌ CSV file not found at: {csv_path}")
            return False
            
        print(f"📁 Uploading CSV data from: {csv_path}")
        
        # First, let's analyze the raw data to understand the preprocessing impact
        raw_df = pd.read_csv(csv_path)
        print(f"📊 Raw data analysis:")
        print(f"   Shape: {raw_df.shape}")
        if 'Sub-Category' in raw_df.columns:
            print(f"   Sub-Categories: {raw_df['Sub-Category'].nunique()}")
            print(f"   Sample categories: {raw_df['Sub-Category'].value_counts().head(5).to_dict()}")
        
        url = "http://localhost:5000/api/upload-csv"
        with open(csv_path, 'rb') as f:
            files = {'file': f}
            response = requests.post(url, files=files)
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ CSV uploaded successfully: {data.get('records_processed', 0)} records")
            print(f"📊 Preprocessing impact: {data.get('original_records', 0)} → {data.get('records_processed', 0)} records")
            print(f"📈 Data quality score: {data.get('preprocessing_summary', {}).get('data_quality_score', 0)}%")
            return True
        else:
            print(f"❌ CSV upload failed: {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Error uploading CSV: {e}")
        return False

def analyze_preprocessing_impact():
    """Analyze how preprocessing affects the data"""
    try:
        # Simulate the preprocessing pipeline locally to understand its impact
        csv_path = os.path.join(os.path.dirname(__file__), '..', 'Sales Forecast', 'data.csv')
        raw_df = pd.read_csv(csv_path)
        
        print(f"\n🔍 PREPROCESSING PIPELINE ANALYSIS:")
        print(f"=" * 50)
        
        # Step 1: Column mapping (simulate API server logic)
        if 'Sub-Category' in raw_df.columns:
            raw_df = raw_df.rename(columns={'Sub-Category': 'Product_Category'})
        if 'Sales' in raw_df.columns:
            raw_df = raw_df.rename(columns={'Sales': 'Revenue'})
        if 'Order Date' in raw_df.columns:
            raw_df['Order_Date'] = pd.to_datetime(raw_df['Order Date'])
        
        print(f"1. After column mapping: {len(raw_df)} rows")
        
        # Step 2: Create Quantity if missing
        if 'Quantity' not in raw_df.columns:
            raw_df['Quantity'] = 1
            print(f"2. Added default Quantity=1")
        
        # Step 3: Create Product_Price
        if 'Product_Price' not in raw_df.columns:
            raw_df['Product_Price'] = raw_df['Revenue'] / raw_df['Quantity']
            print(f"3. Calculated Product_Price from Revenue/Quantity")
        
        # Step 4: Remove outliers (your specific logic)
        before_outliers = len(raw_df)
        raw_df = raw_df[(raw_df['Revenue'] >= 0.01) & (raw_df['Revenue'] <= 100000)]
        raw_df = raw_df[(raw_df['Product_Price'] >= 0.01) & (raw_df['Product_Price'] <= 50000)]
        print(f"4. After outlier removal: {before_outliers} → {len(raw_df)} rows")
        
        # Step 5: Analyze impact on Labels specifically
        labels_data = raw_df[raw_df['Product_Category'] == 'Labels'].copy()
        if len(labels_data) > 0:
            print(f"\n📊 LABELS DATA ANALYSIS:")
            print(f"   Records: {len(labels_data)}")
            print(f"   Revenue range: ${labels_data['Revenue'].min():.2f} - ${labels_data['Revenue'].max():.2f}")
            print(f"   Avg monthly revenue: ${labels_data['Revenue'].mean():.2f}")
            
            # Monthly aggregation (your pipeline)
            monthly_labels = labels_data.groupby(labels_data['Order_Date'].dt.to_period('M')).agg({
                'Revenue': 'sum',
                'Quantity': 'sum',
                'Product_Price': 'mean'
            }).reset_index()
            
            print(f"   Monthly data points: {len(monthly_labels)}")
            print(f"   Monthly revenue avg: ${monthly_labels['Revenue'].mean():.2f}")
            
            # Seasonal analysis
            monthly_labels['Month'] = monthly_labels['Order_Date'].dt.month
            seasonal_avg = monthly_labels.groupby('Month')['Revenue'].mean()
            
            print(f"   Seasonal patterns (top 3 months):")
            top_months = seasonal_avg.sort_values(ascending=False).head(3)
            for month, revenue in top_months.items():
                month_name = datetime(2023, month, 1).strftime('%B')
                print(f"     {month_name}: ${revenue:.0f}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error analyzing preprocessing: {e}")
        return False

def test_pipeline_aware_consistency(product_name):
    """Test consistency while accounting for preprocessing pipeline"""
    try:
        url = "http://localhost:5000/api/enhanced-forecast"
        payload = {
            "product_name": product_name,
            "months_ahead": 1
        }
        
        print(f"\n🔍 Testing {product_name} with pipeline awareness...")
        response = requests.post(url, json=payload)
        
        if response.status_code == 200:
            data = response.json()
            
            # Extract key data
            current_revenue = data.get('currentPeriod', {}).get('avgMonthlyRevenue', 0)
            predicted_revenue = data.get('forecast', {}).get('predictedRevenue', 0)
            growth_rate = data.get('insights', {}).get('revenueGrowth', 0)
            
            print(f"   📊 Pipeline Results:")
            print(f"     Current Revenue: ${current_revenue:.2f}")
            print(f"     Predicted Revenue: ${predicted_revenue:.2f}")
            print(f"     Growth Rate: {growth_rate:.1f}%")
            
            # Get explainable AI data
            explainable = data.get('explainableAI', {})
            main_explanation = explainable.get('main_explanation', [])
            
            # Check seasonal consistency accounting for preprocessing
            seasonal_line = ""
            historical_line = ""
            for line in main_explanation:
                if "Seasonal Impact" in line:
                    seasonal_line = line
                if "Historical Context" in line:
                    historical_line = line
            
            groq_enhanced = explainable.get('groq_enhanced', {})
            groq_seasonal = groq_enhanced.get('seasonal_analysis', {})
            groq_peak_months = groq_seasonal.get('peak_months', [])
            groq_seasonal_impact = groq_seasonal.get('seasonal_impact', '')
            
            print(f"   🌊 Seasonal Analysis:")
            print(f"     Main peaks: {', '.join(groq_peak_months) if groq_peak_months else 'None'}")
            print(f"     Seasonal message: {groq_seasonal_impact[:80]}...")
            print(f"   🕒 Historical: {historical_line[:100]}...")
            
            # Pipeline-aware consistency checks
            issues = []
            
            # 1. Check if seasonal peaks are consistent between sections
            if groq_peak_months:
                main_has_peaks = any(month in seasonal_line for month in groq_peak_months)
                if not main_has_peaks:
                    issues.append(f"Seasonal peaks mismatch: main_explanation vs groq_enhanced")
                else:
                    print(f"   ✅ Seasonal peaks consistent: {', '.join(groq_peak_months)}")
            
            # 2. Check forecast-aware messaging (accounting for preprocessing effects)
            if growth_rate < -10:  # Significant decline
                decline_aware_terms = ['decline', 'challenges', 'decrease', 'won\'t offset', 'consider']
                historical_is_aware = any(term in historical_line.lower() for term in decline_aware_terms)
                seasonal_is_aware = any(term in groq_seasonal_impact.lower() for term in decline_aware_terms)
                
                if historical_is_aware:
                    print(f"   ✅ Historical context is decline-aware")
                else:
                    issues.append("Historical context not decline-aware for significant decline")
                
                if seasonal_is_aware:
                    print(f"   ✅ Seasonal messaging is decline-aware")
                else:
                    issues.append("Seasonal messaging not decline-aware for significant decline")
            
            # 3. Check baseline consistency (critical with your preprocessing)
            model_insights = data.get('modelInsights', {})
            data_points = model_insights.get('dataPoints', 0)
            
            if data_points > 0:
                print(f"   ✅ Model trained on {data_points} preprocessed data points")
            else:
                issues.append("Missing model data points information")
                
            # Final assessment
            if len(issues) == 0:
                print(f"   🎉 {product_name}: PIPELINE-AWARE CONSISTENCY VERIFIED!")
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

def run_pipeline_aware_test():
    if not upload_csv_data():
        return
    
    # Analyze preprocessing impact first
    analyze_preprocessing_impact()
    
    # Test products with pipeline awareness
    test_products = ["Labels", "Binders", "Art"]
    
    print(f"\n🔍 PIPELINE-AWARE CONSISTENCY TEST")
    print("=" * 60)
    
    results = {}
    for product in test_products:
        results[product] = test_pipeline_aware_consistency(product)
    
    print(f"\n📋 PIPELINE-AWARE RESULTS:")
    print("=" * 40)
    consistent_count = sum(results.values())
    for product, is_consistent in results.items():
        status = "✅ CONSISTENT" if is_consistent else "❌ NEEDS WORK"
        print(f"{product:12} : {status}")
    
    print(f"\n🎯 PIPELINE-AWARE SUMMARY: {consistent_count}/{len(test_products)} products consistent")
    
    if consistent_count == len(test_products):
        print("🎉 ALL PRODUCTS PASS PIPELINE-AWARE CONSISTENCY TEST!")
        print("✅ System properly handles your data preprocessing pipeline!")
    else:
        print("⚠️ Some products need pipeline-specific consistency fixes")

if __name__ == "__main__":
    run_pipeline_aware_test()