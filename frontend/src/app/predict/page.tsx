"use client";

import { useState, Suspense } from 'react';
import { useSearchParams } from 'next/navigation';
import { Calculator, AlertTriangle, CheckCircle, Clock, Package, TrendingUp } from 'lucide-react';
import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, ReferenceLine } from 'recharts';

function PredictForm() {
  const searchParams = useSearchParams();
  const initStock = searchParams.get('stock') || '100';
  const initAvg = searchParams.get('avg') || '10';

  const [stock, setStock] = useState(initStock);
  const [avgSales, setAvgSales] = useState(initAvg);
  const [days, setDays] = useState('30');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<any>(null);

  const handlePredict = (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    
    // Mock the backend computation delay
    setTimeout(() => {
      const s = parseInt(stock);
      const avg = parseFloat(avgSales);
      const d = parseInt(days);
      
      const dailyPred = avg * 1.1; // Slight increase for mock
      const totalDemand = dailyPred * d;
      const required = totalDemand * 1.5;
      const reorder = Math.max(0, required - s);
      const daysUntil = Math.floor(s / dailyPred);
      
      let risk = 'LOW';
      if (daysUntil <= 3) risk = 'CRITICAL';
      else if (daysUntil <= 7) risk = 'HIGH';
      else if (daysUntil <= 14) risk = 'MEDIUM';

      // Generate mock chart data
      const chartData = [];
      let currentMockStock = s;
      for (let i = 0; i < d; i++) {
        const demand = dailyPred * (1 + (Math.random() * 0.2 - 0.1)); // Add some noise
        currentMockStock -= demand;
        
        const date = new Date();
        date.setDate(date.getDate() + i);
        
        chartData.push({
          date: date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' }),
          demand: Math.max(0, demand),
          stock: Math.max(0, currentMockStock),
        });
      }

      setResult({
        dailyPred: dailyPred.toFixed(2),
        totalDemand: totalDemand.toFixed(0),
        required: required.toFixed(0),
        reorder: reorder.toFixed(0),
        daysUntil,
        risk,
        chartData
      });
      setLoading(false);
    }, 1500);
  };

  return (
    <div className="flex flex-col lg:flex-row gap-6">
      {/* Input Form */}
      <div className="w-full lg:w-1/3">
        <div className="rounded-2xl border border-slate-800 bg-slate-900 p-6 shadow-xl sticky top-6">
          <div className="mb-6 flex items-center gap-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-indigo-500/10 text-indigo-400 border border-indigo-500/20">
              <Calculator className="h-5 w-5" />
            </div>
            <div>
              <h2 className="text-xl font-bold text-white">Prediction Model</h2>
              <p className="text-sm text-slate-400">Run AI forecast</p>
            </div>
          </div>

          <form onSubmit={handlePredict} className="space-y-5">
            <div>
              <label className="mb-2 block text-sm font-medium text-slate-300">Current Stock (units)</label>
              <input
                type="number"
                required
                value={stock}
                onChange={(e) => setStock(e.target.value)}
                className="w-full rounded-lg border border-slate-700 bg-slate-950 px-4 py-2.5 text-white placeholder:text-slate-600 focus:border-indigo-500 focus:outline-none focus:ring-1 focus:ring-indigo-500 transition-all"
                placeholder="e.g. 150"
              />
            </div>
            
            <div>
              <label className="mb-2 block text-sm font-medium text-slate-300">Historical Avg. Daily Sales</label>
              <input
                type="number"
                step="0.01"
                required
                value={avgSales}
                onChange={(e) => setAvgSales(e.target.value)}
                className="w-full rounded-lg border border-slate-700 bg-slate-950 px-4 py-2.5 text-white placeholder:text-slate-600 focus:border-indigo-500 focus:outline-none focus:ring-1 focus:ring-indigo-500 transition-all"
                placeholder="e.g. 12.5"
              />
            </div>

            <div>
              <label className="mb-2 block text-sm font-medium text-slate-300">Forecast Days Ahead</label>
              <input
                type="number"
                required
                value={days}
                onChange={(e) => setDays(e.target.value)}
                className="w-full rounded-lg border border-slate-700 bg-slate-950 px-4 py-2.5 text-white placeholder:text-slate-600 focus:border-indigo-500 focus:outline-none focus:ring-1 focus:ring-indigo-500 transition-all"
                placeholder="e.g. 30"
              />
            </div>

            <button
              type="submit"
              disabled={loading}
              className="mt-6 flex w-full items-center justify-center gap-2 rounded-lg bg-indigo-600 py-3 text-sm font-semibold text-white shadow-lg shadow-indigo-500/30 hover:bg-indigo-500 transition-all disabled:opacity-70 disabled:cursor-not-allowed"
            >
              {loading ? (
                <>
                  <div className="h-4 w-4 animate-spin rounded-full border-2 border-white border-t-transparent" />
                  Running Model...
                </>
              ) : (
                <>
                  Generate Forecast
                  <TrendingUp className="h-4 w-4" />
                </>
              )}
            </button>
          </form>
        </div>
      </div>

      {/* Results Panel */}
      <div className="w-full lg:w-2/3">
        {result ? (
          <div className="animate-in fade-in slide-in-from-bottom-4 duration-500">
            <div className="rounded-2xl border border-slate-800 bg-slate-900 overflow-hidden shadow-xl">
              {/* Status Header */}
              <div className={`p-6 border-b border-slate-800 ${
                result.risk === 'CRITICAL' ? 'bg-red-500/10' :
                result.risk === 'HIGH' ? 'bg-orange-500/10' :
                result.risk === 'MEDIUM' ? 'bg-amber-500/10' :
                'bg-emerald-500/10'
              }`}>
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-3">
                    {result.risk === 'CRITICAL' || result.risk === 'HIGH' ? (
                      <AlertTriangle className={`h-8 w-8 ${result.risk === 'CRITICAL' ? 'text-red-500' : 'text-orange-500'}`} />
                    ) : (
                      <CheckCircle className="h-8 w-8 text-emerald-500" />
                    )}
                    <div>
                      <h3 className="text-lg font-bold text-white">Risk Level: {result.risk}</h3>
                      <p className={`text-sm ${
                        result.risk === 'CRITICAL' ? 'text-red-400' :
                        result.risk === 'HIGH' ? 'text-orange-400' :
                        result.risk === 'MEDIUM' ? 'text-amber-400' :
                        'text-emerald-400'
                      }`}>
                        {result.risk === 'CRITICAL' ? 'URGENT: Order immediately! Stock running out soon.' :
                         result.risk === 'HIGH' ? 'HIGH PRIORITY: Order within 2-3 days.' :
                         result.risk === 'MEDIUM' ? 'MEDIUM: Plan reorder within a week.' :
                         'LOW: Stock levels are adequate.'}
                      </p>
                    </div>
                  </div>
                  <div className="text-right">
                    <p className="text-sm text-slate-400">Stockout in</p>
                    <p className="text-2xl font-bold text-white">{result.daysUntil > 0 ? `${result.daysUntil} days` : 'Out of stock'}</p>
                  </div>
                </div>
              </div>

              {/* Key Metrics */}
              <div className="grid grid-cols-2 sm:grid-cols-4 divide-x divide-y sm:divide-y-0 divide-slate-800 border-b border-slate-800 bg-slate-900/50">
                <div className="p-4 text-center">
                  <p className="text-xs font-medium uppercase text-slate-500">Daily Demand</p>
                  <p className="mt-1 text-xl font-bold text-slate-200">{result.dailyPred}</p>
                </div>
                <div className="p-4 text-center">
                  <p className="text-xs font-medium uppercase text-slate-500">Total Demand ({days}d)</p>
                  <p className="mt-1 text-xl font-bold text-slate-200">{result.totalDemand}</p>
                </div>
                <div className="p-4 text-center bg-indigo-500/5">
                  <p className="text-xs font-medium uppercase text-indigo-400">Required Stock</p>
                  <p className="mt-1 text-xl font-bold text-indigo-300">{result.required}</p>
                </div>
                <div className="p-4 text-center bg-indigo-500/10">
                  <p className="text-xs font-medium uppercase text-indigo-400">Reorder Qty</p>
                  <p className="mt-1 text-2xl font-bold text-indigo-400">{result.reorder}</p>
                </div>
              </div>

              {/* Chart */}
              <div className="p-6">
                <h3 className="mb-6 text-lg font-semibold text-white">Forecast Trajectory</h3>
                <div className="h-[300px] w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <AreaChart data={result.chartData} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                      <defs>
                        <linearGradient id="colorStock" x1="0" y1="0" x2="0" y2="1">
                          <stop offset="5%" stopColor="#818cf8" stopOpacity={0.3}/>
                          <stop offset="95%" stopColor="#818cf8" stopOpacity={0}/>
                        </linearGradient>
                      </defs>
                      <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" vertical={false} />
                      <XAxis dataKey="date" stroke="#64748b" fontSize={12} tickLine={false} axisLine={false} />
                      <YAxis stroke="#64748b" fontSize={12} tickLine={false} axisLine={false} />
                      <Tooltip 
                        contentStyle={{ backgroundColor: '#0f172a', borderColor: '#1e293b', borderRadius: '8px', color: '#f1f5f9' }}
                        itemStyle={{ color: '#818cf8' }}
                      />
                      <ReferenceLine y={0} stroke="#ef4444" strokeDasharray="3 3" label={{ position: 'insideTopLeft', value: 'Stockout', fill: '#ef4444', fontSize: 12 }} />
                      <Area type="monotone" dataKey="stock" stroke="#818cf8" strokeWidth={2} fillOpacity={1} fill="url(#colorStock)" />
                    </AreaChart>
                  </ResponsiveContainer>
                </div>
              </div>
            </div>
          </div>
        ) : (
          <div className="flex h-full min-h-[500px] flex-col items-center justify-center rounded-2xl border border-dashed border-slate-700 bg-slate-900/30 p-12 text-center">
            <div className="mb-4 rounded-full bg-slate-800/50 p-4">
              <TrendingUp className="h-10 w-10 text-slate-500" />
            </div>
            <h3 className="text-xl font-semibold text-slate-300">Ready to Forecast</h3>
            <p className="mt-2 max-w-md text-sm text-slate-500">
              Enter the current stock level and historical sales data in the form, then generate a forecast to see predictions and risk analysis.
            </p>
          </div>
        )}
      </div>
    </div>
  );
}

export default function Predict() {
  return (
    <div className="flex flex-col gap-6 p-8 h-full">
      <div>
        <h1 className="text-3xl font-bold tracking-tight text-white">Demand Prediction</h1>
        <p className="text-slate-400 mt-1">Estimate future inventory needs based on historical data.</p>
      </div>
      <Suspense fallback={<div className="text-slate-400 p-4">Loading predictor...</div>}>
        <PredictForm />
      </Suspense>
    </div>
  );
}
