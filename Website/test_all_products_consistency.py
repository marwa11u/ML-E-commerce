#!/usr/bin/env python3
"""
Comprehensive Pipeline-Aware Consistency Test for ALL Products
Tests every single product in the dataset for forecast consistency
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

class ComprehensiveConsistencyTester:
    def __init__(self):
        self.results = {}
        self.api_healthy = False
        self.products_to_test = []
        
    def check_api_health(self):
        """Check if API server is running"""
        try:
            response = requests.get(f"{API_BASE_URL}/health", timeout=10)
            if response.status_code == 200:
                self.api_healthy = True
                print("✅ API server is healthy and running")
                return True
            else:
                print(f"❌ API server returned status: {response.status_code}")
                return False
        except requests.exceptions.ConnectionError:
            print("❌ Cannot connect to API server. Make sure it's running on localhost:5000")
            return False
        except Exception as e:
            print(f"❌ Error checking API health: {e}")
            return False
    
    def upload_data_to_api(self):
        """Upload the test data to the API server"""
        try:
            sf_data_path = os.path.join('..', 'Sales Forecast', 'data.csv')
            if not os.path.exists(sf_data_path):
                print(f"❌ Data file not found at: {sf_data_path}")
                return False
            
            print("📤 Uploading data to API server...")
            
            with open(sf_data_path, 'rb') as f:
                files = {'file': ('data.csv', f, 'text/csv')}
                response = requests.post(f"{API_BASE_URL}/upload-csv", 
                                       files=files, timeout=60)
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ Data uploaded successfully: {result['records_processed']} records processed")
                print(f"📊 Found {result['products_found']} products")
                return True
            else:
                print(f"❌ Data upload failed: {response.status_code}")
                if response.headers.get('content-type', '').startswith('application/json'):
                    error_info = response.json()
                    print(f"   Error: {error_info.get('error', 'Unknown error')}")
                return False
                
        except Exception as e:
            print(f"❌ Error uploading data: {e}")
            return False
    
    def load_all_products(self):
        """Load and get all available products from the dataset"""
        try:
            # Load the data.csv from Sales Forecast folder
            sf_data_path = os.path.join('..', 'Sales Forecast', 'data.csv')
            
            if not os.path.exists(sf_data_path):
                print(f"❌ Data file not found at: {sf_data_path}")
                return []
            
            print(f"📂 Loading data from: {sf_data_path}")
            df = pd.read_csv(sf_data_path)
            
            # Map columns to expected format
            column_mapping = {}
            if 'Order Date' in df.columns:
                column_mapping['Order_Date'] = 'Order Date'
            if 'Sub-Category' in df.columns:
                column_mapping['Product_Category'] = 'Sub-Category'
            if 'Sales' in df.columns:
                column_mapping['Revenue'] = 'Sales'
            
            # Rename columns to standard format
            df = df.rename(columns={v: k for k, v in column_mapping.items()})
            
            # Parse dates
            df['Order_Date'] = pd.to_datetime(df['Order_Date'], errors='coerce')
            
            # Apply preprocessing pipeline
            processed_df = preprocess_uploaded_data(df)
            
            # Get all unique products
            products = sorted(processed_df['Product_Category'].unique())
            self.products_to_test = products
            
            print(f"📊 Found {len(products)} products to test")
            return products
            
        except Exception as e:
            print(f"❌ Error loading products: {e}")
            return []
    
    def analyze_preprocessing_impact(self, product_name):
        """Analyze how preprocessing affects seasonal patterns for a product"""
        try:
            # Load raw data
            sf_data_path = os.path.join('..', 'Sales Forecast', 'data.csv')
            df = pd.read_csv(sf_data_path)
            
            # Map columns to expected format
            column_mapping = {}
            if 'Order Date' in df.columns:
                column_mapping['Order_Date'] = 'Order Date'
            if 'Sub-Category' in df.columns:
                column_mapping['Product_Category'] = 'Sub-Category'
            if 'Sales' in df.columns:
                column_mapping['Revenue'] = 'Sales'
            
            df = df.rename(columns={v: k for k, v in column_mapping.items()})
            df['Order_Date'] = pd.to_datetime(df['Order_Date'], errors='coerce')
            
            # Apply preprocessing (same as API server)
            processed_df = preprocess_uploaded_data(df)
            
            # Filter for product and create monthly aggregation
            product_data = processed_df[processed_df['Product_Category'] == product_name].copy()
            
            if len(product_data) == 0:
                return None
            
            # Monthly aggregation (matching API server pipeline)
            monthly_data = product_data.groupby(product_data['Order_Date'].dt.to_period('M')).agg({
                'Revenue': 'sum',
                'Quantity': 'sum',
                'Product_Price': 'mean'
            }).reset_index()
            
            monthly_data['Order_Date'] = monthly_data['Order_Date'].dt.to_timestamp()
            monthly_data = monthly_data.sort_values('Order_Date')
            
            # Analyze seasonal patterns
            monthly_data['Month'] = monthly_data['Order_Date'].dt.month
            seasonal_avg = monthly_data.groupby('Month')['Revenue'].mean()
            strongest_months = seasonal_avg.nlargest(2).index.tolist()
            
            current_revenue = monthly_data['Revenue'].tail(6).mean()  # 6-month average like Enhanced ML
            
            return {
                'monthly_records': len(monthly_data),
                'seasonal_peaks': strongest_months,
                'current_revenue': current_revenue,
                'total_records': len(product_data),
                'date_range': {
                    'start': product_data['Order_Date'].min(),
                    'end': product_data['Order_Date'].max()
                }
            }
            
        except Exception as e:
            print(f"⚠️ Error analyzing preprocessing for {product_name}: {e}")
            return None
    
    def test_product_consistency(self, product_name):
        """Test consistency for a single product with pipeline awareness"""
        print(f"\n🔍 Testing {product_name}...")
        
        # Analyze preprocessing impact first
        preprocessing_info = self.analyze_preprocessing_impact(product_name)
        if not preprocessing_info:
            return {
                'product': product_name,
                'status': 'FAILED',
                'error': 'Could not analyze preprocessing impact',
                'consistency_score': 0
            }
        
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
                return {
                    'product': product_name,
                    'status': 'API_ERROR',
                    'error': f'API returned {response.status_code}',
                    'consistency_score': 0
                }
            
            forecast_data = response.json()
            
            # Extract key data
            predicted_revenue = forecast_data['forecast']['predictedRevenue']
            current_revenue = forecast_data['currentPeriod']['avgMonthlyRevenue']
            explainable_ai = forecast_data.get('explainableAI', {})
            
            if not explainable_ai or explainable_ai.get('error'):
                return {
                    'product': product_name,
                    'status': 'EXPLAINABLE_AI_ERROR',
                    'error': 'Explainable AI not available',
                    'consistency_score': 0
                }
            
            # Calculate forecast direction and growth
            growth_rate = ((predicted_revenue - current_revenue) / current_revenue * 100) if current_revenue > 0 else 0
            forecast_direction = 'increasing' if growth_rate > 1 else 'decreasing' if growth_rate < -1 else 'stable'
            
            print(f"   📊 Forecast: ${predicted_revenue:.2f} (Current: ${current_revenue:.2f})")
            print(f"   📈 Growth: {growth_rate:.1f}% ({forecast_direction})")
            
            # Test consistency across all sections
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
            
            # 4. Test seasonal peak consistency with preprocessing awareness
            seasonal_info = explainable_ai.get('seasonal_analysis', {})
            if seasonal_info:
                strongest_months_api = seasonal_info.get('strongest_months', [])
                strongest_months_local = preprocessing_info['seasonal_peaks']
                
                # Ensure both are lists and handle potential conversion issues
                if not isinstance(strongest_months_api, list):
                    strongest_months_api = [strongest_months_api] if strongest_months_api else []
                if not isinstance(strongest_months_local, list):
                    strongest_months_local = [strongest_months_local] if strongest_months_local else []
                
                # Convert to integers for comparison
                try:
                    strongest_months_api = [int(x) for x in strongest_months_api if x is not None]
                    strongest_months_local = [int(x) for x in strongest_months_local if x is not None]
                    
                    # Allow for slight variations due to monthly aggregation effects
                    months_match = len(set(strongest_months_api) & set(strongest_months_local)) > 0
                    if not months_match and len(strongest_months_api) > 0 and len(strongest_months_local) > 0:
                        consistency_issues.append(f"Seasonal peaks mismatch: API={strongest_months_api}, Local={strongest_months_local}")
                except (ValueError, TypeError) as e:
                    consistency_issues.append(f"Seasonal data format error: {e}")
            
            # 5. Test baseline revenue consistency (Enhanced ML vs Explainable AI)
            try:
                local_revenue = float(preprocessing_info['current_revenue'])
                api_revenue = float(current_revenue)
                baseline_consistency = abs(api_revenue - local_revenue) / max(api_revenue, local_revenue, 1) < 0.1
                if not baseline_consistency:
                    consistency_issues.append(f"Baseline revenue mismatch: API=${api_revenue:.2f}, Local=${local_revenue:.2f}")
            except (ValueError, TypeError, KeyError) as e:
                consistency_issues.append(f"Baseline revenue comparison error: {e}")
            
            # Calculate consistency score
            total_tests = 5  # Number of consistency tests
            passed_tests = total_tests - len(consistency_issues)
            consistency_score = (passed_tests / total_tests) * 100
            
            # Determine status
            if len(consistency_issues) == 0:
                status = 'PASSED'
                print(f"   ✅ All consistency tests passed!")
            else:
                status = 'INCONSISTENT'
                print(f"   ❌ Found {len(consistency_issues)} consistency issues:")
                for issue in consistency_issues:
                    print(f"      • {issue}")
            
            return {
                'product': product_name,
                'status': status,
                'consistency_score': consistency_score,
                'forecast_data': {
                    'predicted_revenue': predicted_revenue,
                    'current_revenue': current_revenue,
                    'growth_rate': growth_rate,
                    'direction': forecast_direction
                },
                'preprocessing_info': preprocessing_info,
                'consistency_issues': consistency_issues,
                'tests_passed': passed_tests,
                'total_tests': total_tests
            }
            
        except Exception as e:
            print(f"   ❌ Error testing {product_name}: {e}")
            return {
                'product': product_name,
                'status': 'ERROR',
                'error': str(e),
                'consistency_score': 0
            }
    
    def run_comprehensive_test(self):
        """Run consistency test on ALL products"""
        print("🚀 Starting Comprehensive Pipeline-Aware Consistency Test")
        print("=" * 80)
        
        # Check API health
        if not self.check_api_health():
            print("❌ Cannot proceed without healthy API server")
            return
        
        # Upload data to API server
        if not self.upload_data_to_api():
            print("❌ Cannot proceed without data in API server")
            return
        
        # Load all products
        products = self.load_all_products()
        if not products:
            print("❌ No products found to test")
            return
        
        print(f"\n🧪 Testing ALL {len(products)} products for consistency...")
        print("This comprehensive test will:")
        print("• Check forecast-aware messaging alignment")
        print("• Validate seasonal pattern consistency with preprocessing")
        print("• Verify baseline revenue calculations")
        print("• Test cross-section consistency")
        print("• Account for monthly aggregation effects")
        
        # Test each product
        all_results = []
        passed_products = []
        failed_products = []
        
        start_time = time.time()
        
        for i, product in enumerate(products, 1):
            print(f"\n{'='*60}")
            print(f"Progress: {i}/{len(products)} - Testing {product}")
            print(f"{'='*60}")
            
            result = self.test_product_consistency(product)
            all_results.append(result)
            
            if result['status'] == 'PASSED':
                passed_products.append(product)
            else:
                failed_products.append(product)
            
            # Add small delay to avoid overwhelming the API
            time.sleep(0.5)
        
        # Calculate overall statistics
        total_time = time.time() - start_time
        total_products = len(products)
        passed_count = len(passed_products)
        failed_count = len(failed_products)
        overall_pass_rate = (passed_count / total_products) * 100
        
        # Calculate average consistency score
        valid_scores = [r['consistency_score'] for r in all_results if 'consistency_score' in r]
        avg_consistency_score = sum(valid_scores) / len(valid_scores) if valid_scores else 0
        
        print(f"\n{'='*80}")
        print("🎯 COMPREHENSIVE CONSISTENCY TEST RESULTS")
        print(f"{'='*80}")
        print(f"📊 Total Products Tested: {total_products}")
        print(f"✅ Passed: {passed_count} ({(passed_count/total_products)*100:.1f}%)")
        print(f"❌ Failed: {failed_count} ({(failed_count/total_products)*100:.1f}%)")
        print(f"📈 Average Consistency Score: {avg_consistency_score:.1f}%")
        print(f"⏱️ Total Test Time: {total_time:.1f} seconds")
        
        if passed_count == total_products:
            print(f"\n🎉 PERFECT SCORE! All {total_products} products show 100% consistency!")
            print("✨ Your ML forecasting system is fully consistent across all products!")
        else:
            print(f"\n⚠️ Issues found in {failed_count} products:")
            for product in failed_products:
                result = next(r for r in all_results if r['product'] == product)
                print(f"   • {product}: {result.get('error', 'Consistency issues detected')}")
        
        # Detailed breakdown by category
        print(f"\n📋 DETAILED RESULTS BY PRODUCT:")
        print("-" * 80)
        print(f"{'Product':<25} {'Status':<12} {'Score':<8} {'Issues':<8}")
        print("-" * 80)
        
        for result in all_results:
            product = result['product']
            status = result['status']
            score = result.get('consistency_score', 0)
            issues = len(result.get('consistency_issues', []))
            
            status_emoji = "✅" if status == "PASSED" else "❌"
            print(f"{product:<25} {status_emoji} {status:<10} {score:>6.1f}% {issues:>6}")
        
        print("-" * 80)
        
        # Summary by issue type
        if failed_count > 0:
            print(f"\n🔍 COMMON ISSUE PATTERNS:")
            issue_types = {}
            for result in all_results:
                for issue in result.get('consistency_issues', []):
                    issue_type = issue.split(':')[0] if ':' in issue else issue.split()[0:3]
                    issue_type = ' '.join(issue_type) if isinstance(issue_type, list) else issue_type
                    issue_types[issue_type] = issue_types.get(issue_type, 0) + 1
            
            for issue_type, count in sorted(issue_types.items(), key=lambda x: x[1], reverse=True):
                print(f"   • {issue_type}: {count} products affected")
        
        print(f"\n{'='*80}")
        if overall_pass_rate == 100:
            print("🎊 CONGRATULATIONS! Your system achieves perfect consistency across ALL products!")
            print("🚀 Ready for production use with complete forecast reliability!")
        else:
            print(f"📊 System consistency: {overall_pass_rate:.1f}% - Review failed products above")
        
        return all_results

def main():
    tester = ComprehensiveConsistencyTester()
    results = tester.run_comprehensive_test()
    
    # Save results to file
    if results:
        with open('comprehensive_consistency_results.json', 'w') as f:
            json.dump(results, f, indent=2, default=str)
        print(f"\n💾 Detailed results saved to: comprehensive_consistency_results.json")

if __name__ == "__main__":
    main()