"use client";

import { useState } from "react";
import { RouteForm } from "@/components/RouteForm";
import { PredictionResults } from "@/components/PredictionResults";
import { motion } from "framer-motion";
import { MapPin, ArrowRight, Truck } from "lucide-react";

export default function Dashboard() {
  const [results, setResults] = useState<any>(null);
  const [isLoading, setIsLoading] = useState(false);

  const handlePredict = async (data: any) => {
    setIsLoading(true);
    // Simulate API call for the frontend demonstration
    await new Promise((resolve) => setTimeout(resolve, 1500));
    
    // Mock response based on the backend ML models
    setResults({
      cost: Math.floor(Math.random() * 500) + 100,
      duration: Math.floor(Math.random() * 48) + 12,
      reliability: (Math.random() * 0.2 + 0.8).toFixed(2), // 80-100%
      carbon: Math.floor(Math.random() * 200) + 50,
      routeType: Math.random() > 0.5 ? "SHIP" : "AIR",
    });
    
    setIsLoading(false);
  };

  return (
    <div className="flex flex-col gap-8 pb-12">
      <div className="flex flex-col gap-2">
        <h1 className="text-4xl font-extrabold tracking-tight">
          Route <span className="text-gradient">Optimization</span>
        </h1>
        <p className="text-foreground/60 max-w-2xl">
          Leverage our advanced ML models to predict cost, duration, reliability, and carbon emissions for your shipments.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
        <motion.div 
          className="lg:col-span-5"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5 }}
        >
          <div className="glass-card rounded-2xl p-6 relative overflow-hidden">
            <div className="absolute top-0 right-0 p-4 opacity-10">
              <Truck className="w-32 h-32" />
            </div>
            <h2 className="text-xl font-semibold mb-6 flex items-center gap-2">
              <MapPin className="w-5 h-5 text-primary" />
              Configure Shipment
            </h2>
            <RouteForm onSubmit={handlePredict} isLoading={isLoading} />
          </div>
        </motion.div>

        <motion.div 
          className="lg:col-span-7"
          initial={{ opacity: 0, x: 20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ duration: 0.5, delay: 0.2 }}
        >
          {results ? (
            <PredictionResults data={results} />
          ) : (
            <div className="glass rounded-2xl border border-border/50 h-[500px] flex flex-col items-center justify-center text-center p-8">
              <div className="bg-primary/10 p-6 rounded-full mb-6">
                <MapPin className="w-12 h-12 text-primary opacity-50" />
              </div>
              <h3 className="text-xl font-medium mb-2">Ready for Prediction</h3>
              <p className="text-foreground/50 max-w-sm">
                Fill out the shipment details and click analyze to generate ML-powered route predictions.
              </p>
            </div>
          )}
        </motion.div>
      </div>
    </div>
  );
}
