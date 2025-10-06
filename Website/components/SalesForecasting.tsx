"use client";

import React, { useState, useEffect } from "react";
import { safeFormatCurrency } from "@/lib/utils";
import CSVUploader from "./CSVUploader";

interface Product {
  name: string;
  totalRecords: number;
  uniqueProducts: number;
  avgMonthlyRevenue: number;
  avgMonthlyUnits: number;
  dateRange: string;
}

interface ExplainableAI {
  main_explanation: string[];
  seasonal_analysis: {
    seasonal_impact: string;
    strongest_months: Array<[string, number]>;
    weakest_months: Array<[string, number]>;
    seasonal_strength: "High" | "Moderate" | "Low";
    additional_insights?: string;
    peak_months?: string[];
  };
  trend_analysis: {
    trend_explanation: string;
    trend_direction: "up" | "down" | "stable";
    trend_strength: number;
    momentum: number | string;
    recent_performance: number;
    trend_insights?: string;
  };
  volatility_analysis: {
    volatility_explanation: string;
    stability_trend: string;
    coefficient_variation: number;
    predictability: "High" | "Medium" | "Low";
    risk_insight?: string;
  };
  historical_analysis: {
    yoy_patterns: string[];
    best_performance: string;
    worst_performance: string;
    historical_context: string;
    data_span_months: number;
    performance_trend?: string;
  };
  prediction_factors: {
    seasonal_impact: number;
    trend_impact: number;
    momentum_impact: number;
    stability_factor: number;
  };
  groq_enhanced?: {
    executive_summary: string;
    detailed_reasoning: string;
    key_insights: string[];
    strategic_implications: string[];
    confidence_explanation: string;
  };
  error?: boolean;
}

interface SalesForecast {
  productName: string;
  currentPeriod: {
    avgMonthlyRevenue: number;
    avgMonthlyUnits: number;
    avgPricePerUnit: number;
  };
  forecast: {
    predictedRevenue: number;
    predictedUnits: number;
    predictedPrice: number;
    confidence: number;
    trend: "up" | "down" | "stable";
  };
  profitability: {
    expectedProfit: number;
    profitMargin: number;
    demandRisk: "low" | "medium" | "high";
    riskExplanation?: string;
    riskFactors?: {
      demandVolatility: string;
      revenueVolatility: string;
      dataMonths: number;
      compositeRiskScore: string;
    };
  };
  insights: {
    revenueGrowth: number;
    seasonality: string;
    marketTrend: string;
  };
  explainableAI?: ExplainableAI;
}

interface UploadedData {
  filename: string;
  records: any[];
  totalRows: number;
  uploadTimestamp?: string;
}

interface SalesForecastingProps {
  hasUploadedData?: boolean;
  onDataUpload?: () => void;
}

// Helper function to render markdown-style text
const renderMarkdownText = (text: string) => {
  // Simple markdown rendering for **bold** text
  const parts = text.split(/(\*\*.*?\*\*)/g);
  return parts.map((part, index) => {
    if (part.startsWith("**") && part.endsWith("**")) {
      return <strong key={index}>{part.slice(2, -2)}</strong>;
    }
    return part;
  });
};

export default function SalesForecasting({
  hasUploadedData = false,
  onDataUpload,
}: SalesForecastingProps) {
  const [products, setProducts] = useState<Product[]>([]);
  const [selectedProduct, setSelectedProduct] = useState<string>("");
  const [forecast, setForecast] = useState<SalesForecast | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [isLoadingExplainableAI, setIsLoadingExplainableAI] = useState(false);
  const [loadingStages, setLoadingStages] = useState({
    seasonal: false,
    trends: false,
    volatility: false,
    historical: false,
  });
  const [isLoadingProducts, setIsLoadingProducts] = useState(false);
  const [isUploading, setIsUploading] = useState(false);
  const [uploadedData, setUploadedData] = useState<UploadedData | null>(null);
  const [showDataPreview, setShowDataPreview] = useState(false);

  // Format text with Markdown-style formatting
  const formatText = (text: string): JSX.Element => {
    if (!text) return <span>{text}</span>;

    // First split by **bold** patterns
    const boldParts = text.split(/(\*\*[^*]+\*\*)/g);

    return (
      <span>
        {boldParts.map((part, index) => {
          // Check if this part is bold (wrapped with **)
          if (part.startsWith("**") && part.endsWith("**")) {
            // Remove ** and make bold
            const boldText = part.slice(2, -2);
            return (
              <strong key={index} className="font-semibold text-slate-800">
                {boldText}
              </strong>
            );
          }

          // Check for italic _text_ patterns in non-bold parts
          const italicParts = part.split(/(_[^_]+_)/g);
          if (italicParts.length > 1) {
            return (
              <span key={index}>
                {italicParts.map((italicPart, italicIndex) => {
                  if (italicPart.startsWith("_") && italicPart.endsWith("_")) {
                    const italicText = italicPart.slice(1, -1);
                    return (
                      <em key={italicIndex} className="italic text-slate-700">
                        {italicText}
                      </em>
                    );
                  }
                  return <span key={italicIndex}>{italicPart}</span>;
                })}
              </span>
            );
          }

          // Regular text
          return <span key={index}>{part}</span>;
        })}
      </span>
    );
  };

  // Default settings
  const forecastMonths = 1;

  // Load saved data from localStorage on component mount
  useEffect(() => {
    const savedData = localStorage.getItem("uploadedData");
    if (savedData) {
      try {
        const parsedData = JSON.parse(savedData);
        setUploadedData(parsedData);
        console.log(
          "Restored uploaded data from localStorage:",
          parsedData.filename
        );
      } catch (error) {
        console.error("Error parsing saved data:", error);
        localStorage.removeItem("uploadedData");
      }
    }
  }, []);

  // Save data to localStorage whenever uploadedData changes
  useEffect(() => {
    if (uploadedData) {
      localStorage.setItem("uploadedData", JSON.stringify(uploadedData));
      console.log(
        "Saved uploaded data to localStorage:",
        uploadedData.filename
      );
    }
  }, [uploadedData]);

  useEffect(() => {
    // Only fetch products if we have uploaded data
    if (uploadedData) {
      fetchProducts();
    }
  }, [uploadedData]);

  const fetchProducts = async () => {
    setIsLoadingProducts(true);
    try {
      const response = await fetch("http://localhost:5000/api/products");
      if (response.ok) {
        const data = await response.json();
        setProducts(data);
      }
    } catch (error) {
      console.error("Error fetching products:", error);
      setProducts([]);
    } finally {
      setIsLoadingProducts(false);
    }
  };

  const handleProductSelect = async (productName: string) => {
    setSelectedProduct(productName);
    setIsLoading(true);
    setIsLoadingExplainableAI(true);
    setLoadingStages({
      seasonal: false,
      trends: false,
      volatility: false,
      historical: false,
    });

    try {
      // Use enhanced forecast endpoint for better results
      const response = await fetch(
        "http://localhost:5000/api/enhanced-forecast",
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            product_name: productName,
            months_ahead: forecastMonths,
          }),
        }
      );

      if (response.ok) {
        const result = await response.json();

        // Handle enhanced API format
        if (result.productName && result.forecast) {
          console.log("✅ Enhanced forecast result:", result);

          // Create forecast object without explainable AI first (for fast display)
          const forecastData = {
            productName: result.productName,
            currentPeriod: {
              avgMonthlyRevenue: result.currentPeriod?.avgMonthlyRevenue || 0,
              avgMonthlyUnits: result.currentPeriod?.avgMonthlyUnits || 0,
              avgPricePerUnit: result.currentPeriod?.avgPricePerUnit || 0,
            },
            forecast: {
              predictedRevenue: result.forecast.predictedRevenue,
              predictedUnits: result.forecast.predictedUnits,
              predictedPrice: result.forecast.predictedPrice,
              confidence: result.forecast.confidence,
              trend: result.forecast.trend,
            },
            profitability: {
              expectedProfit: result.profitability?.expectedProfit || 0,
              profitMargin: result.profitability?.profitMargin || 25,
              demandRisk: result.profitability?.demandRisk || "medium",
              riskExplanation:
                result.profitability?.riskExplanation ||
                `Model confidence: ${result.forecast.confidence}%`,
              riskFactors: result.profitability?.riskFactors,
            },
            insights: {
              revenueGrowth:
                result.insights?.revenueGrowth ||
                result.forecast.revenueGrowth ||
                0,
              seasonality: result.insights?.seasonality || "minimal",
              marketTrend:
                result.insights?.marketTrend || result.forecast.trend,
            },
          };

          // Set forecast immediately (fast display)
          setForecast(forecastData);
          setIsLoading(false); // Stop main loading

          // Handle explainable AI with progressive loading
          if (result.explainableAI) {
            console.log(
              "🧠 Explainable AI available:",
              !!result.explainableAI.groq_enhanced
            );

            // Start loading stages
            setLoadingStages({
              seasonal: true,
              trends: true,
              volatility: true,
              historical: true,
            });

            // Progressive loading simulation - each section appears when ready
            const sections = ["seasonal", "trends", "volatility", "historical"];
            sections.forEach((section, index) => {
              setTimeout(() => {
                setLoadingStages((prev) => ({ ...prev, [section]: false }));

                // Set the full explainable AI data on first section completion
                if (index === 0) {
                  setForecast((prev) =>
                    prev
                      ? { ...prev, explainableAI: result.explainableAI }
                      : null
                  );
                }

                // Complete loading when all sections are done
                if (index === sections.length - 1) {
                  setIsLoadingExplainableAI(false);
                }
              }, (index + 1) * 900); // Stagger by 900ms each for better visual effect
            });
          } else {
            console.log("⚠️ No explainable AI in response");
            setIsLoadingExplainableAI(false);
          }
        }
        // Handle old format as fallback
        else if (result.success && result.monthlyForecasts?.[0]) {
          console.log("⚠️ Using fallback format");
          const data = result.monthlyForecasts[0];
          const product = products.find((p) => p.name === productName);

          const avgPrice = product
            ? product.avgMonthlyRevenue / product.avgMonthlyUnits
            : 0;

          // Use API's growth rate instead of calculating our own
          const revenueGrowth =
            result.insights?.revenueGrowth ||
            result.forecast?.revenueGrowth ||
            (product
              ? ((data.salesForecast.revenue - product.avgMonthlyRevenue) /
                  product.avgMonthlyRevenue) *
                100
              : 0);

          const getConfidenceFromRisk = (riskLevel: string) => {
            switch (riskLevel?.toLowerCase()) {
              case "low":
                return 92;
              case "medium":
                return 78;
              case "high":
                return 65;
              default:
                return 78;
            }
          };

          const confidence = getConfidenceFromRisk(
            data.financialAnalysis.demandRiskLevel
          );

          setForecast({
            productName: result.productName,
            currentPeriod: {
              avgMonthlyRevenue: product?.avgMonthlyRevenue || 0,
              avgMonthlyUnits: product?.avgMonthlyUnits || 0,
              avgPricePerUnit: avgPrice,
            },
            forecast: {
              predictedRevenue: data.salesForecast.revenue,
              predictedUnits: data.salesForecast.units,
              predictedPrice: data.salesForecast.pricePerUnit,
              confidence: confidence,
              trend:
                revenueGrowth > 5
                  ? "up"
                  : revenueGrowth < -5
                  ? "down"
                  : "stable",
            },
            profitability: {
              expectedProfit: data.financialAnalysis.expectedProfit,
              profitMargin: data.financialAnalysis.profitMarginPercent,
              demandRisk:
                data.financialAnalysis.demandRiskLevel.toLowerCase() as
                  | "low"
                  | "medium"
                  | "high",
              riskExplanation: data.financialAnalysis.riskExplanation,
              riskFactors: data.financialAnalysis.riskFactors,
            },
            insights: {
              revenueGrowth,
              seasonality:
                Math.abs(revenueGrowth) > 15
                  ? "High seasonal impact"
                  : "Stable demand",
              marketTrend:
                revenueGrowth > 10
                  ? "Growing market"
                  : revenueGrowth < -10
                  ? "Declining market"
                  : "Mature market",
            },
          });
        } else {
          console.error("❌ Unexpected API response format:", result);
          // Show error message to user
          alert(
            `Error: API returned unexpected format. Please check console for details.`
          );
        }
      } else {
        console.error(
          "❌ API request failed:",
          response.status,
          response.statusText
        );
        const errorText = await response.text();
        console.error("Error details:", errorText);
        alert(
          `Error: API request failed (${response.status}). Please check console for details.`
        );
      }
    } catch (error) {
      console.error("❌ Network error fetching forecast:", error);
      alert(
        `Network error: ${error}. Please check if the API server is running on http://localhost:5000`
      );
    } finally {
      setIsLoading(false);
      setIsLoadingExplainableAI(false);
    }
  };

  const getDemandColor = (growth: number) => {
    if (growth > 15) return "text-green-600 bg-green-50 border-green-200";
    if (growth > 5) return "text-blue-600 bg-blue-50 border-blue-200";
    if (growth > 0) return "text-yellow-600 bg-yellow-50 border-yellow-200";
    return "text-orange-600 bg-orange-50 border-orange-200";
  };

  const handleUploadSuccess = (result: any, filename: string) => {
    setIsUploading(true);

    setTimeout(() => {
      setIsUploading(false);

      // Use actual sample data from API response
      const sampleData = result.sample_data || [];
      const totalRows =
        result.records_processed || result.original_records || 0;

      console.log("Upload result:", result); // Debug log
      console.log("Created sample records:", sampleData); // Debug log

      const newUploadedData = {
        filename: filename,
        records: sampleData,
        totalRows: totalRows,
        uploadTimestamp: new Date().toISOString(), // Add timestamp for reference
      };

      setUploadedData(newUploadedData);

      onDataUpload?.();
      setSelectedProduct("");
      setForecast(null);

      // Data uploaded successfully
    }, 2000);
  };

  const clearStoredData = () => {
    localStorage.removeItem("uploadedData");
    setUploadedData(null);
    setSelectedProduct("");
    setForecast(null);
    setProducts([]);

    // Data cleared successfully
  };

  const formatPreviewData = () => {
    if (!uploadedData) {
      return (
        <div className="text-center py-8 text-slate-500">
          <p>No data available</p>
        </div>
      );
    }

    // If no records, show info message
    if (!uploadedData.records || uploadedData.records.length === 0) {
      return (
        <div className="bg-slate-50 rounded-lg p-4 font-mono text-sm">
          <div className="font-semibold mb-3 text-slate-800">
            Data Preview: {uploadedData.filename}
          </div>
          <div className="text-slate-600 mb-4">
            File uploaded successfully with{" "}
            {uploadedData.totalRows.toLocaleString()} rows
          </div>
          <div className="text-center py-8 text-slate-500">
            <p>Preview data not available</p>
          </div>
        </div>
      );
    }

    const records = uploadedData.records; // Show all records (up to 100)
    const headers = Object.keys(records[0] || {});

    if (headers.length === 0) {
      return (
        <div className="text-center py-8 text-slate-500">
          <p>Unable to preview data structure</p>
        </div>
      );
    }

    return (
      <div className="bg-slate-50 rounded-lg p-4 font-mono text-sm max-w-4xl">
        <div className="font-semibold mb-4 text-slate-800">
          {uploadedData.filename}
        </div>

        {/* Simple Table Container */}
        <div className="bg-white rounded border overflow-hidden">
          <table className="w-full text-xs">
            {/* Header */}
            <thead className="bg-slate-100">
              <tr>
                {headers.map((header) => (
                  <th
                    key={header}
                    className="text-left p-2 font-semibold text-slate-700 border-r last:border-r-0"
                  >
                    {header}
                  </th>
                ))}
              </tr>
            </thead>

            {/* Data Rows */}
            <tbody>
              {records.map((record, idx) => (
                <tr
                  key={idx}
                  className={`border-b hover:bg-slate-50 ${
                    idx % 2 === 0 ? "bg-white" : "bg-slate-25"
                  }`}
                >
                  {headers.map((header) => (
                    <td
                      key={header}
                      className="p-2 text-slate-600 border-r last:border-r-0"
                    >
                      {String(record[header] || "")}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <div className="text-right mt-3 text-xs text-slate-400">
          +{(uploadedData.totalRows - records.length).toLocaleString()} rows
        </div>
      </div>
    );
  };

  return (
    <div className="max-w-7xl mx-auto">
      {/* Upload Button Area */}
      {/* Upload Data Bar - Only show when data is loaded */}
      {uploadedData && (
        <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-4 mb-6">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-4">
              <div className="relative">
                <input
                  type="file"
                  accept=".csv"
                  onChange={(e) => {
                    const file = e.target.files?.[0];
                    if (file) {
                      setIsUploading(true);
                      // Use the same upload logic from CSVUploader
                      const formData = new FormData();
                      formData.append("file", file);

                      fetch("http://localhost:5000/api/upload", {
                        method: "POST",
                        body: formData,
                      })
                        .then((response) => response.json())
                        .then((data) => {
                          if (data.filename) {
                            handleUploadSuccess(data, data.filename);
                          } else {
                            console.error("Upload failed:", data);
                            setIsUploading(false);
                          }
                        })
                        .catch((error) => {
                          console.error("Error uploading file:", error);
                          setIsUploading(false);
                        });
                    }
                  }}
                  className="absolute inset-0 w-full h-full opacity-0 cursor-pointer"
                  id="upload-new-data"
                />
                <label
                  htmlFor="upload-new-data"
                  className="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg transition-colors flex items-center space-x-2 text-sm font-medium cursor-pointer"
                >
                  <svg
                    className="w-4 h-4"
                    fill="none"
                    stroke="currentColor"
                    viewBox="0 0 24 24"
                  >
                    <path
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      strokeWidth={2}
                      d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-8l-4-4m0 0L8 8m4-4v12"
                    />
                  </svg>
                  <span>Upload New Data</span>
                </label>
              </div>

              {/* Data Info */}
              <div className="flex items-center space-x-6">
                <div className="flex items-center space-x-2 text-sm">
                  <svg
                    className="w-4 h-4 text-green-500"
                    fill="none"
                    stroke="currentColor"
                    viewBox="0 0 24 24"
                  >
                    <path
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      strokeWidth={2}
                      d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"
                    />
                  </svg>
                  <span className="text-slate-700 font-medium">
                    Using: {uploadedData.filename}
                  </span>
                </div>

                <div className="flex items-center space-x-4 text-xs text-slate-500">
                  <div className="flex items-center space-x-1">
                    <svg
                      className="w-3 h-3"
                      fill="none"
                      stroke="currentColor"
                      viewBox="0 0 24 24"
                    >
                      <path
                        strokeLinecap="round"
                        strokeLinejoin="round"
                        strokeWidth={2}
                        d="M9 17V7m0 10a2 2 0 01-2 2H5a2 2 0 01-2-2V7a2 2 0 012-2h2a2 2 0 012 2m0 10a2 2 0 002 2h2a2 2 0 002-2M9 7a2 2 0 012-2h2a2 2 0 012 2m0 10V7m0 10a2 2 0 002 2h2a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2h2a2 2 0 002-2z"
                      />
                    </svg>
                    <span>{uploadedData.totalRows.toLocaleString()} rows</span>
                  </div>
                  <div className="flex items-center space-x-1">
                    <svg
                      className="w-3 h-3"
                      fill="none"
                      stroke="currentColor"
                      viewBox="0 0 24 24"
                    >
                      <path
                        strokeLinecap="round"
                        strokeLinejoin="round"
                        strokeWidth={2}
                        d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10"
                      />
                    </svg>
                    <span>{products.length} categories</span>
                  </div>
                </div>
              </div>
            </div>

            <div className="flex items-center space-x-2">
              {/* Eye icon for data preview */}
              <button
                onClick={() => setShowDataPreview(true)}
                className="p-2 text-slate-400 hover:text-slate-600 hover:bg-slate-100 rounded-lg transition-colors"
                title="Preview data"
              >
                <svg
                  className="w-4 h-4"
                  fill="none"
                  stroke="currentColor"
                  viewBox="0 0 24 24"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M15 12a3 3 0 11-6 0 3 3 0 016 0z"
                  />
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z"
                  />
                </svg>
              </button>

              {/* Clear data button */}
              <button
                onClick={clearStoredData}
                className="p-2 text-red-400 hover:text-red-600 hover:bg-red-50 rounded-lg transition-colors"
                title="Clear stored data"
              >
                <svg
                  className="w-4 h-4"
                  fill="none"
                  stroke="currentColor"
                  viewBox="0 0 24 24"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"
                  />
                </svg>
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Main Content */}
      {!uploadedData ? (
        /* Single column layout when no data uploaded */
        <div className="max-w-2xl mx-auto">
          <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-8">
            <div className="text-center mb-6">
              <h3 className="text-xl font-semibold text-slate-800 mb-2">
                Upload Data to Get Started
              </h3>
              <p className="text-slate-600">
                Upload your sales data to view forecasting and revenue
                predictions
              </p>
            </div>

            {/* Direct File Upload */}
            <div className="max-w-md mx-auto">
              {isUploading ? (
                <div className="text-center py-8">
                  <div className="relative">
                    <div className="animate-spin w-12 h-12 border-4 border-blue-500 border-t-transparent rounded-full mx-auto mb-6"></div>
                    <div className="absolute inset-0 w-12 h-12 border-4 border-blue-200 rounded-full mx-auto animate-pulse"></div>
                  </div>
                  <h4 className="text-lg font-semibold text-slate-800 mb-2">
                    Processing Your Data
                  </h4>
                  <p className="text-slate-600">
                    This may take a few moments...
                  </p>
                </div>
              ) : (
                <div className="space-y-4">
                  <CSVUploader onUploadSuccess={handleUploadSuccess} />

                  {/* Required Format Info */}
                  <div className="bg-slate-50 rounded-lg p-4">
                    <h4 className="font-medium text-slate-800 mb-3 flex items-center text-sm">
                      <svg
                        className="w-4 h-4 text-blue-600 mr-2"
                        fill="none"
                        stroke="currentColor"
                        viewBox="0 0 24 24"
                      >
                        <path
                          strokeLinecap="round"
                          strokeLinejoin="round"
                          strokeWidth={2}
                          d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"
                        />
                      </svg>
                      Required Columns
                    </h4>
                    <div className="grid grid-cols-2 gap-2 text-sm text-slate-600">
                      <div>
                        • <span className="font-medium">InvoiceDate</span>
                      </div>
                      <div>
                        • <span className="font-medium">Description</span>
                      </div>
                      <div>
                        • <span className="font-medium">Quantity</span>
                      </div>
                      <div>
                        • <span className="font-medium">UnitPrice</span>
                      </div>
                    </div>
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>
      ) : (
        /* Multi-column layout when data is uploaded */
        <div className="grid lg:grid-cols-3 gap-6">
          {/* Product List */}
          <div className="lg:col-span-1">
            <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6">
              <h3 className="font-semibold text-slate-800 mb-4">
                Sub-Categories ({products.length})
              </h3>

              {isLoadingProducts ? (
                <div className="flex items-center justify-center py-8">
                  <div className="animate-spin rounded-full h-6 w-6 border-b-2 border-blue-600"></div>
                </div>
              ) : (
                <div className="space-y-2 max-h-96 overflow-y-auto">
                  {products.map((product) => (
                    <button
                      key={product.name}
                      onClick={() => handleProductSelect(product.name)}
                      className={`w-full text-left p-3 rounded-lg border transition-all ${
                        selectedProduct === product.name
                          ? "border-blue-500 bg-blue-50"
                          : "border-slate-200 hover:border-slate-300 hover:bg-slate-50"
                      }`}
                    >
                      <div className="font-medium text-slate-800 text-sm mb-1">
                        {product.name}
                      </div>
                      <div className="text-xs text-slate-500">
                        Avg: {safeFormatCurrency(product.avgMonthlyRevenue)}
                        /month
                      </div>
                    </button>
                  ))}
                </div>
              )}
            </div>
          </div>

          {/* Main Content */}
          <div className="lg:col-span-2">
            {!selectedProduct ? (
              <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-12 text-center">
                <div className="w-16 h-16 bg-gradient-to-r from-green-500 to-emerald-500 rounded-full flex items-center justify-center mx-auto mb-4">
                  <svg
                    className="w-8 h-8 text-white"
                    fill="none"
                    stroke="currentColor"
                    viewBox="0 0 24 24"
                  >
                    <path
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      strokeWidth={2}
                      d="M12 8c-1.657 0-3 .895-3 2s1.343 2 3 2 3 .895 3 2-1.343 2-3 2m0-8c1.11 0 2.08.402 2.599 1M12 8V7m0 1v8m0 0v1m0-1c-1.11 0-2.08-.402-2.599-1"
                    />
                  </svg>
                </div>
                <h3 className="text-xl font-semibold text-slate-800 mb-2">
                  Select a Product
                </h3>
                <p className="text-slate-600">
                  Choose a sub-category to view sales forecasting and revenue
                  predictions
                </p>
              </div>
            ) : isLoading ? (
              <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-12 text-center">
                <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-green-600 mx-auto mb-4"></div>
                <h3 className="text-lg font-semibold text-slate-800 mb-2">
                  Analyzing Sales Trends
                </h3>
                <p className="text-slate-600">
                  Predicting revenue patterns for {selectedProduct}...
                </p>
              </div>
            ) : (
              forecast && (
                <div className="space-y-6">
                  {/* Header */}
                  <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6">
                    <div className="flex items-center justify-between">
                      <div>
                        <h3 className="text-xl font-bold text-slate-800">
                          {forecast.productName}
                        </h3>
                        <p className="text-slate-600">
                          Sales forecast for next {forecastMonths} month
                          {forecastMonths > 1 ? "s" : ""}
                        </p>
                      </div>
                      <div className="text-right">
                        <div
                          className={`inline-flex items-center px-3 py-1 rounded-full text-sm font-medium border ${getDemandColor(
                            forecast.insights.revenueGrowth
                          )}`}
                        >
                          {forecast.insights.revenueGrowth > 15
                            ? "🚀 HIGH DEMAND"
                            : forecast.insights.revenueGrowth > 5
                            ? "� STEADY DEMAND"
                            : forecast.insights.revenueGrowth > 0
                            ? "� MODERATE DEMAND"
                            : "⚠️ LOW DEMAND"}
                        </div>
                      </div>
                    </div>
                  </div>

                  {/* Key Revenue Metrics */}
                  <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
                    <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6 text-center">
                      <div className="text-2xl font-bold text-green-600 mb-1">
                        {safeFormatCurrency(forecast.forecast.predictedRevenue)}
                      </div>
                      <div className="text-sm text-slate-600 font-medium">
                        Predicted Revenue
                      </div>
                      <div className="text-xs text-slate-500 mt-1">
                        Next month
                      </div>
                    </div>

                    <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6 text-center">
                      <div className="text-2xl font-bold text-blue-600 mb-1">
                        {Math.round(
                          forecast.forecast.predictedUnits
                        ).toLocaleString()}
                      </div>
                      <div className="text-sm text-slate-600 font-medium">
                        Units Expected
                      </div>
                      <div className="text-xs text-slate-500 mt-1">
                        Expected sales
                      </div>
                    </div>

                    <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6 text-center">
                      <div className="text-2xl font-bold text-purple-600 mb-1">
                        {forecast.insights.revenueGrowth > 20
                          ? "⭐"
                          : forecast.insights.revenueGrowth > 10
                          ? "📈"
                          : forecast.insights.revenueGrowth > 0
                          ? "✅"
                          : "📉"}
                      </div>
                      <div className="text-sm text-slate-600 font-medium">
                        {forecast.insights.revenueGrowth > 20
                          ? "Top Performer"
                          : forecast.insights.revenueGrowth > 10
                          ? "Rising Star"
                          : forecast.insights.revenueGrowth > 0
                          ? "Steady Growth"
                          : "Needs Attention"}
                      </div>
                      <div className="text-xs text-slate-500 mt-1">
                        Performance status
                      </div>
                    </div>

                    <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6 text-center">
                      <div className="text-2xl font-bold text-orange-600 mb-1">
                        {forecast.insights.revenueGrowth > 0 ? "+" : ""}
                        {forecast.insights.revenueGrowth.toFixed(1)}%
                      </div>
                      <div className="text-sm text-slate-600 font-medium">
                        Growth Rate
                      </div>
                      <div className="text-xs text-slate-500 mt-1">
                        vs. current period
                      </div>
                    </div>
                  </div>

                  {/* Explainable AI Analysis */}
                  <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6">
                    <h4 className="font-semibold text-slate-800 mb-6 flex items-center">
                      <div
                        className="flex items-center mr-2"
                        title={
                          forecast.explainableAI?.groq_enhanced
                            ? "Enhanced with Groq AI (Llama 3.3 70B)"
                            : "Statistical Analysis Fallback"
                        }
                      >
                        <svg
                          className={`w-5 h-5 mr-2 ${
                            forecast.explainableAI?.groq_enhanced
                              ? "text-green-500"
                              : "text-amber-500"
                          }`}
                          fill="none"
                          stroke="currentColor"
                          viewBox="0 0 24 24"
                        >
                          <path
                            strokeLinecap="round"
                            strokeLinejoin="round"
                            strokeWidth={2}
                            d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z"
                          />
                        </svg>
                      </div>
                      Explainable AI - Why This Forecast?
                      {isLoadingExplainableAI && (
                        <div className="ml-3 flex items-center">
                          <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-blue-600"></div>
                          <span className="ml-2 text-sm text-slate-600">
                            Generating AI insights...
                          </span>
                        </div>
                      )}
                    </h4>

                    {/* Loading State */}
                    {isLoadingExplainableAI ? (
                      <div className="text-center py-8">
                        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600 mx-auto mb-4"></div>
                        <p className="text-slate-600">
                          🧠 AI is analyzing your data patterns...
                        </p>
                        <p className="text-xs text-slate-500 mt-1">
                          This may take a few seconds
                        </p>
                      </div>
                    ) : forecast.explainableAI &&
                      !forecast.explainableAI.error ? (
                      <div>
                        {/* Analysis Breakdown */}
                        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                          {/* Seasonal Analysis */}
                          <div className="space-y-3">
                            <h5 className="font-semibold text-slate-700 flex items-center">
                              <span className="text-blue-500 mr-2">🌊</span>
                              Seasonal Impact
                              {loadingStages.seasonal && (
                                <div className="ml-2 animate-spin rounded-full h-4 w-4 border-b-2 border-blue-500"></div>
                              )}
                            </h5>
                            {loadingStages.seasonal ? (
                              <div className="bg-blue-50 rounded-lg p-4 animate-pulse">
                                <div className="h-4 bg-blue-200 rounded mb-2"></div>
                                <div className="h-3 bg-blue-200 rounded w-3/4"></div>
                              </div>
                            ) : (
                              <div className="bg-blue-50 rounded-lg p-4">
                                <p className="text-sm text-slate-700 mb-2">
                                  {formatText(
                                    forecast.explainableAI.seasonal_analysis
                                      .seasonal_impact
                                  )}
                                </p>
                                {forecast.explainableAI.seasonal_analysis
                                  .additional_insights && (
                                  <p className="text-xs text-slate-600 mb-2 italic">
                                    {formatText(
                                      forecast.explainableAI.seasonal_analysis
                                        .additional_insights
                                    )}
                                  </p>
                                )}
                                <div className="text-xs text-slate-600">
                                  <strong>Seasonal Strength:</strong>{" "}
                                  {
                                    forecast.explainableAI.seasonal_analysis
                                      .seasonal_strength
                                  }
                                </div>
                                {forecast.explainableAI.seasonal_analysis
                                  .strongest_months.length > 0 && (
                                  <div className="text-xs text-green-700 mt-1">
                                    <strong>Peak months:</strong>{" "}
                                    {forecast.explainableAI.seasonal_analysis.strongest_months
                                      .slice(0, 2)
                                      .map(([month]) => month)
                                      .join(", ")}
                                  </div>
                                )}
                              </div>
                            )}
                          </div>

                          {/* Trend Analysis */}
                          <div className="space-y-3">
                            <h5 className="font-semibold text-slate-700 flex items-center">
                              <span className="text-green-500 mr-2">📈</span>
                              Market Trends
                              {loadingStages.trends && (
                                <div className="ml-2 animate-spin rounded-full h-4 w-4 border-b-2 border-green-500"></div>
                              )}
                            </h5>
                            {loadingStages.trends ? (
                              <div className="bg-green-50 rounded-lg p-4 animate-pulse">
                                <div className="h-4 bg-green-200 rounded mb-2"></div>
                                <div className="h-3 bg-green-200 rounded w-2/3"></div>
                              </div>
                            ) : (
                              <div className="bg-green-50 rounded-lg p-4">
                                <p className="text-sm text-slate-700 mb-2">
                                  {formatText(
                                    forecast.explainableAI.trend_analysis
                                      .trend_explanation
                                  )}
                                </p>
                                {forecast.explainableAI.trend_analysis
                                  .trend_insights && (
                                  <p className="text-xs text-slate-600 mb-2 italic">
                                    {formatText(
                                      forecast.explainableAI.trend_analysis
                                        .trend_insights
                                    )}
                                  </p>
                                )}
                                <div className="grid grid-cols-2 gap-2 text-xs text-slate-600">
                                  <div>
                                    <strong>Direction:</strong>{" "}
                                    {
                                      forecast.explainableAI.trend_analysis
                                        .trend_direction
                                    }
                                  </div>
                                  <div>
                                    <strong>Momentum:</strong>{" "}
                                    {(() => {
                                      const momentum =
                                        forecast.explainableAI.trend_analysis
                                          .momentum;
                                      // Handle both string ("+2.5%") and number formats
                                      if (typeof momentum === "string") {
                                        return momentum;
                                      } else if (typeof momentum === "number") {
                                        return `${
                                          momentum > 0 ? "+" : ""
                                        }${momentum.toFixed(1)}%`;
                                      }
                                      return "N/A";
                                    })()}
                                  </div>
                                </div>
                              </div>
                            )}
                          </div>

                          {/* Volatility Analysis */}
                          <div className="space-y-3">
                            <h5 className="font-semibold text-slate-700 flex items-center">
                              <span className="text-purple-500 mr-2">📊</span>
                              Market Stability
                              {loadingStages.volatility && (
                                <div className="ml-2 animate-spin rounded-full h-4 w-4 border-b-2 border-purple-500"></div>
                              )}
                            </h5>
                            {loadingStages.volatility ? (
                              <div className="bg-purple-50 rounded-lg p-4 animate-pulse">
                                <div className="h-4 bg-purple-200 rounded mb-2"></div>
                                <div className="h-3 bg-purple-200 rounded w-4/5"></div>
                              </div>
                            ) : (
                              <div className="bg-purple-50 rounded-lg p-4">
                                <p className="text-sm text-slate-700 mb-2">
                                  {formatText(
                                    forecast.explainableAI.volatility_analysis
                                      .volatility_explanation
                                  )}
                                </p>
                                <p className="text-xs text-slate-600">
                                  {formatText(
                                    forecast.explainableAI.volatility_analysis
                                      .stability_trend
                                  )}
                                </p>
                                {forecast.explainableAI.volatility_analysis
                                  .risk_insight && (
                                  <p className="text-xs text-slate-600 mb-2 italic">
                                    {formatText(
                                      forecast.explainableAI.volatility_analysis
                                        .risk_insight
                                    )}
                                  </p>
                                )}
                                <div className="text-xs text-slate-600 mt-1">
                                  <strong>Predictability:</strong>{" "}
                                  {
                                    forecast.explainableAI.volatility_analysis
                                      .predictability
                                  }
                                </div>
                              </div>
                            )}
                          </div>

                          {/* Historical Context */}
                          <div className="space-y-3">
                            <h5 className="font-semibold text-slate-700 flex items-center">
                              <span className="text-orange-500 mr-2">🕒</span>
                              Historical Context
                              {loadingStages.historical && (
                                <div className="ml-2 animate-spin rounded-full h-4 w-4 border-b-2 border-orange-500"></div>
                              )}
                            </h5>
                            {loadingStages.historical ? (
                              <div className="bg-orange-50 rounded-lg p-4 animate-pulse">
                                <div className="h-4 bg-orange-200 rounded mb-2"></div>
                                <div className="h-3 bg-orange-200 rounded w-3/4 mb-1"></div>
                                <div className="h-3 bg-orange-200 rounded w-2/3"></div>
                              </div>
                            ) : (
                              <div className="bg-orange-50 rounded-lg p-4">
                                <p className="text-sm text-slate-700 mb-2">
                                  {formatText(
                                    forecast.explainableAI.historical_analysis
                                      .historical_context
                                  )}
                                </p>
                                {forecast.explainableAI.historical_analysis
                                  .performance_trend && (
                                  <p className="text-xs text-slate-600 mb-2 italic">
                                    {formatText(
                                      forecast.explainableAI.historical_analysis
                                        .performance_trend
                                    )}
                                  </p>
                                )}
                                <div className="text-xs text-slate-600 space-y-1">
                                  <div>
                                    <strong>Data span:</strong>{" "}
                                    {
                                      forecast.explainableAI.historical_analysis
                                        .data_span_months
                                    }{" "}
                                    months
                                  </div>
                                  {forecast.explainableAI.historical_analysis
                                    .yoy_patterns.length > 0 && (
                                    <div>
                                      <strong>YoY Growth:</strong>{" "}
                                      {formatText(
                                        forecast.explainableAI
                                          .historical_analysis.yoy_patterns[
                                          forecast.explainableAI
                                            .historical_analysis.yoy_patterns
                                            .length - 1
                                        ]
                                      )}
                                    </div>
                                  )}
                                </div>
                              </div>
                            )}
                          </div>
                        </div>
                      </div>
                    ) : forecast.profitability.riskExplanation ? (
                      <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6">
                        <h4 className="font-semibold text-slate-800 mb-4 flex items-center">
                          <svg
                            className="w-5 h-5 text-amber-500 mr-2"
                            fill="none"
                            stroke="currentColor"
                            viewBox="0 0 24 24"
                          >
                            <path
                              strokeLinecap="round"
                              strokeLinejoin="round"
                              strokeWidth={2}
                              d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"
                            />
                          </svg>
                          Risk Analysis
                        </h4>
                        <div className="bg-slate-50 rounded-lg p-4">
                          <p className="text-slate-700 leading-relaxed">
                            {formatText(forecast.profitability.riskExplanation)}
                          </p>
                        </div>
                      </div>
                    ) : (
                      <div className="text-center py-8">
                        <p className="text-slate-600">
                          No explainable AI data available
                        </p>
                      </div>
                    )}
                  </div>
                </div>
              )
            )}
          </div>
        </div>
      )}

      {/* Data Preview Popup */}
      {showDataPreview && uploadedData && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-xl shadow-xl max-w-4xl w-full mx-4 max-h-[80vh] overflow-hidden">
            <div className="flex items-center justify-between p-6 border-b">
              <h3 className="font-semibold text-slate-800">Data Preview</h3>
              <button
                onClick={() => setShowDataPreview(false)}
                className="text-slate-400 hover:text-slate-600"
              >
                <svg
                  className="w-5 h-5"
                  fill="none"
                  stroke="currentColor"
                  viewBox="0 0 24 24"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M6 18L18 6M6 6l12 12"
                  />
                </svg>
              </button>
            </div>

            <div className="p-6 overflow-y-auto">{formatPreviewData()}</div>
          </div>
        </div>
      )}
    </div>
  );
}
