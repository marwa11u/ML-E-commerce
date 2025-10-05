"use client";

import React, { useState, useRef } from "react";
import { safeFormatNumber } from "@/lib/utils";

interface UploadResult {
  message: string;
  records_processed: number;
  original_records: number;
  date_range: {
    start: string;
    end: string;
  };
  products_found: number;
  product_categories: string[];
  preprocessing_summary: {
    data_quality_score: number;
    date_range_days: number;
    avg_monthly_records: number;
  };
}

interface CSVUploaderProps {
  onUploadSuccess?: (result: UploadResult, filename: string) => void;
}

export default function CSVUploader({ onUploadSuccess }: CSVUploaderProps) {
  const [isUploading, setIsUploading] = useState(false);
  const [uploadResult, setUploadResult] = useState<UploadResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleFileUpload = async (
    event: React.ChangeEvent<HTMLInputElement>
  ) => {
    const file = event.target.files?.[0];
    if (!file) return;

    setIsUploading(true);
    setError(null);
    setUploadResult(null);

    try {
      const formData = new FormData();
      formData.append("file", file);

      const response = await fetch("http://localhost:5000/api/upload-csv", {
        method: "POST",
        body: formData,
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.error || "Upload failed");
      }

      setUploadResult(data);
      if (onUploadSuccess) {
        onUploadSuccess(data, file.name);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Upload failed");
    } finally {
      setIsUploading(false);
    }
  };

  const handleDrop = (event: React.DragEvent<HTMLDivElement>) => {
    event.preventDefault();
    const files = event.dataTransfer.files;
    if (files.length > 0) {
      const file = files[0];
      if (file.type === "text/csv" || file.name.endsWith(".csv")) {
        // Simulate file input change
        if (fileInputRef.current) {
          const dt = new DataTransfer();
          dt.items.add(file);
          fileInputRef.current.files = dt.files;
          handleFileUpload({ target: { files: dt.files } } as any);
        }
      } else {
        setError("Please upload a CSV file");
      }
    }
  };

  const handleDragOver = (event: React.DragEvent<HTMLDivElement>) => {
    event.preventDefault();
  };

  const resetUpload = () => {
    setUploadResult(null);
    setError(null);
    if (fileInputRef.current) {
      fileInputRef.current.value = "";
    }
  };

  return (
    <div>
      {!uploadResult && (
        <div
          className={`border-2 border-dashed rounded-xl p-8 text-center transition-all duration-200 ${
            isUploading
              ? "border-blue-400 bg-blue-50"
              : "border-slate-300 hover:border-blue-400 hover:bg-slate-50 cursor-pointer"
          }`}
          onDrop={handleDrop}
          onDragOver={handleDragOver}
          onClick={() => !isUploading && fileInputRef.current?.click()}
        >
          {isUploading ? (
            <div className="space-y-3">
              <div className="animate-spin rounded-full h-8 w-8 border-2 border-blue-600 border-t-transparent mx-auto"></div>
              <p className="text-blue-600 font-medium">Uploading...</p>
            </div>
          ) : (
            <div className="space-y-4">
              <div className="w-12 h-12 mx-auto bg-slate-100 rounded-lg flex items-center justify-center">
                <svg
                  className="w-6 h-6 text-slate-600"
                  fill="none"
                  stroke="currentColor"
                  viewBox="0 0 24 24"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12"
                  />
                </svg>
              </div>
              <div>
                <p className="text-slate-700 font-medium mb-1">
                  Drop your CSV file here
                </p>
                <p className="text-slate-500 text-sm">or click to browse</p>
              </div>
              <input
                ref={fileInputRef}
                type="file"
                accept=".csv"
                onChange={handleFileUpload}
                className="hidden"
              />
            </div>
          )}
        </div>
      )}

      {error && (
        <div className="mt-4 p-4 bg-red-50 border border-red-200 rounded-lg">
          <div className="flex items-center">
            <svg
              className="w-5 h-5 text-red-500 mr-2"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"
              />
            </svg>
            <p className="text-red-700 font-medium">Upload Error</p>
          </div>
          <p className="text-red-600 mt-1">{error}</p>
          <button
            onClick={resetUpload}
            className="mt-2 text-red-600 hover:text-red-800 underline text-sm"
          >
            Try Again
          </button>
        </div>
      )}

      {uploadResult && (
        <div className="mt-4 p-4 bg-green-50 border border-green-200 rounded-lg">
          <div className="flex items-center justify-between mb-3">
            <div className="flex items-center">
              <svg
                className="w-5 h-5 text-green-500 mr-2"
                fill="none"
                stroke="currentColor"
                viewBox="0 0 24 24"
              >
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={2}
                  d="M5 13l4 4L19 7"
                />
              </svg>
              <p className="text-green-800 font-medium">Upload Successful!</p>
            </div>
            <button
              onClick={resetUpload}
              className="text-green-600 hover:text-green-800 underline text-sm"
            >
              Upload Different File
            </button>
          </div>

          <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mt-4">
            <div className="text-center">
              <div className="text-2xl font-bold text-green-600">
                {safeFormatNumber(uploadResult.records_processed)}
              </div>
              <div className="text-sm text-green-700">Clean Records</div>
              <div className="text-xs text-slate-500">
                ({safeFormatNumber(uploadResult.original_records)} original)
              </div>
            </div>
            <div className="text-center">
              <div className="text-2xl font-bold text-blue-600">
                {uploadResult.preprocessing_summary.data_quality_score}%
              </div>
              <div className="text-sm text-blue-700">Data Quality</div>
            </div>
            <div className="text-center">
              <div className="text-2xl font-bold text-purple-600">
                {uploadResult.products_found}
              </div>
              <div className="text-sm text-purple-700">Categories</div>
            </div>
            <div className="text-center">
              <div className="text-2xl font-bold text-indigo-600">
                {safeFormatNumber(
                  uploadResult.preprocessing_summary.avg_monthly_records
                )}
              </div>
              <div className="text-sm text-indigo-700">Avg Monthly Records</div>
            </div>
          </div>

          <div className="mt-4 p-3 bg-slate-50 rounded-lg">
            <div className="flex justify-between text-sm text-slate-600">
              <span>Date Range:</span>
              <span className="font-medium">
                {uploadResult.date_range.start} to {uploadResult.date_range.end}
              </span>
            </div>
            <div className="flex justify-between text-sm text-slate-600 mt-1">
              <span>Time Span:</span>
              <span className="font-medium">
                {uploadResult.preprocessing_summary.date_range_days} days
              </span>
            </div>
          </div>

          <div className="mt-4">
            <p className="text-sm font-medium text-slate-700 mb-2">
              Product Categories Found:
            </p>
            <div className="flex flex-wrap gap-2">
              {uploadResult.product_categories.map((category) => (
                <span
                  key={category}
                  className="px-2 py-1 bg-blue-100 text-blue-800 text-xs rounded-full"
                >
                  {category}
                </span>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
