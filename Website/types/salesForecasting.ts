export interface Product {
  name: string;
  totalRecords: number;
  uniqueProducts: number;
  avgMonthlyRevenue: number;
  avgMonthlyUnits: number;
  dateRange: string;
}

export interface ExplainableAI {
  main_explanation: string[];
  seasonal_analysis: {
    seasonal_impact: string;
    strongest_months: Array<[string, number]>;
    weakest_months: Array<[string, number]>;
    seasonal_strength: "High" | "Moderate" | "Low";
  };
  trend_analysis: {
    trend_explanation: string;
    trend_direction: "up" | "down" | "stable";
    trend_strength: number;
    momentum: number;
    recent_performance: number;
  };
  volatility_analysis: {
    volatility_explanation: string;
    stability_trend: string;
    coefficient_variation: number;
    predictability: "High" | "Medium" | "Low";
  };
  historical_analysis: {
    yoy_patterns: string[];
    best_performance: string;
    worst_performance: string;
    historical_context: string;
    data_span_months: number;
  };
  prediction_factors: {
    seasonal_impact: number;
    trend_impact: number;
    momentum_impact: number;
    stability_factor: number;
  };
  strategic_recommendations?: {
    pricing_strategy: string;
    marketing_focus: string;
    inventory_planning: string;
    risk_management: string;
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

export interface SalesForecast {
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

export interface UploadedData {
  filename: string;
  records: any[];
  totalRows: number;
  uploadTimestamp?: string;
}

export interface SalesForecastingProps {
  hasUploadedData?: boolean;
  onDataUpload?: () => void;
}
