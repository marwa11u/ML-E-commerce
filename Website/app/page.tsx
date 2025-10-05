"use client";

import React, { useState } from "react";
import SalesForecasting from "@/components/SalesForecasting";

type TabType = "sales" | "segmentation";

export default function Home() {
  const [activeTab, setActiveTab] = useState<TabType>("sales");
  const [hasUploadedData, setHasUploadedData] = useState(false);

  const handleDataUpload = () => {
    setHasUploadedData(true);
  };

  const tabs = [
    {
      id: "sales" as TabType,
      name: "Sales Forecast",
      icon: "💰",
      description: "AI-powered predictions",
    },
    {
      id: "segmentation" as TabType,
      name: "Customer Segmentation",
      icon: "👥",
      description: "Coming soon",
    },
  ];

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 via-blue-50 to-indigo-50">
      {/* Header */}
      <header className="bg-white/90 backdrop-blur-md border-b border-slate-200/50 sticky top-0 z-20 shadow-sm">
        <div className="max-w-7xl mx-auto px-6 py-5">
          <div className="flex items-center justify-center">
            <div className="flex items-center space-x-4">
              <div className="w-10 h-10 bg-gradient-to-br from-blue-500 to-indigo-600 rounded-xl flex items-center justify-center shadow-lg">
                <svg
                  className="w-6 h-6 text-white"
                  fill="none"
                  stroke="currentColor"
                  viewBox="0 0 24 24"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z"
                  />
                </svg>
              </div>
              <div>
                <h1 className="text-2xl font-bold bg-gradient-to-r from-blue-600 via-indigo-600 to-purple-600 bg-clip-text text-transparent">
                  Smart Ecommerce Analytics
                </h1>
                <p className="text-slate-500 text-sm font-medium">
                  AI-powered sales forecasting and customer insights
                </p>
              </div>
            </div>
          </div>
        </div>
      </header>

      {/* Navigation Tabs */}
      <nav className="bg-white/95 backdrop-blur-sm border-b border-slate-200 sticky top-16 z-10">
        <div className="max-w-7xl mx-auto px-6">
          <div className="flex justify-center relative">
            <div className="flex relative">
              {/* Sliding indicator bar */}
              <div
                className="absolute bottom-0 h-0.5 bg-gradient-to-r from-blue-500 to-indigo-600 transition-all duration-500 ease-out"
                style={{
                  width: "50%",
                  left: activeTab === "sales" ? "0%" : "50%",
                }}
              />

              {tabs.map((tab, index) => (
                <button
                  key={tab.id}
                  onClick={() => setActiveTab(tab.id)}
                  className={`px-8 py-4 font-medium text-sm transition-all duration-300 ease-out ${
                    activeTab === tab.id
                      ? "text-blue-600"
                      : "text-slate-600 hover:text-slate-900"
                  }`}
                >
                  <div className="flex items-center space-x-3">
                    <span className="text-lg">{tab.icon}</span>
                    <div>
                      <div className="font-semibold">{tab.name}</div>
                      <div className="text-xs text-slate-500">
                        {tab.description}
                      </div>
                    </div>
                  </div>

                  {/* Coming soon indicator */}
                  {tab.id === "segmentation" && (
                    <div className="absolute top-2 right-2 w-2 h-2 bg-purple-500 rounded-full animate-pulse"></div>
                  )}
                </button>
              ))}
            </div>
          </div>
        </div>
      </nav>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-6 py-8">
        {activeTab === "sales" ? (
          <SalesForecasting
            hasUploadedData={hasUploadedData}
            onDataUpload={handleDataUpload}
          />
        ) : (
          <div className="flex items-center justify-center min-h-[60vh]">
            <div className="text-center max-w-md">
              <div className="w-20 h-20 bg-gradient-to-r from-purple-500 to-pink-500 rounded-full flex items-center justify-center mx-auto mb-6">
                <svg
                  className="w-10 h-10 text-white"
                  fill="none"
                  stroke="currentColor"
                  viewBox="0 0 24 24"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0zm6 3a2 2 0 11-4 0 2 2 0 014 0zM7 10a2 2 0 11-4 0 2 2 0 014 0z"
                  />
                </svg>
              </div>
              <h3 className="text-2xl font-bold text-slate-800 mb-4">
                Customer Segmentation
              </h3>
              <p className="text-slate-600 mb-6">
                Advanced customer segmentation and behavioral analysis features
                are coming soon!
              </p>
              <div className="bg-purple-50 text-purple-700 px-4 py-2 rounded-lg inline-block">
                🚧 Under Development
              </div>
            </div>
          </div>
        )}
      </main>

      {/* Background decoration */}
      <div className="fixed inset-0 -z-10 overflow-hidden pointer-events-none">
        <div className="absolute top-1/4 -right-64 w-96 h-96 bg-gradient-to-l from-blue-400/10 to-transparent rounded-full blur-3xl"></div>
        <div className="absolute bottom-1/4 -left-64 w-96 h-96 bg-gradient-to-r from-indigo-400/10 to-transparent rounded-full blur-3xl"></div>
      </div>
    </div>
  );
}
