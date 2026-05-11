"use client";

import { motion } from "framer-motion";
import { DollarSign, Clock, ShieldCheck, Leaf, Plane, Ship } from "lucide-react";

export function PredictionResults({ data }: { data: any }) {
  const container = {
    hidden: { opacity: 0 },
    show: {
      opacity: 1,
      transition: { staggerChildren: 0.1 }
    }
  };

  const item = {
    hidden: { opacity: 0, y: 20 },
    show: { opacity: 1, y: 0, transition: { type: "spring", stiffness: 300, damping: 24 } }
  };

  return (
    <div className="glass rounded-2xl p-6 md:p-8 h-full">
      <div className="flex items-center justify-between mb-8">
        <div>
          <h2 className="text-2xl font-bold">Prediction Analysis</h2>
          <p className="text-foreground/60 text-sm mt-1">AI-generated optimal route metrics</p>
        </div>
        <div className="px-4 py-2 bg-primary/20 text-primary border border-primary/30 rounded-full text-sm font-semibold flex items-center gap-2 shadow-[0_0_15px_rgba(59,130,246,0.3)]">
          {data.routeType === "AIR" ? <Plane className="w-4 h-4" /> : <Ship className="w-4 h-4" />}
          Suggested: {data.routeType} Route
        </div>
      </div>

      <motion.div 
        className="grid grid-cols-1 md:grid-cols-2 gap-4"
        variants={container}
        initial="hidden"
        animate="show"
      >
        <ResultCard 
          icon={<DollarSign className="w-5 h-5 text-emerald-400" />}
          label="Estimated Cost"
          value={`$${data.cost.toLocaleString()}`}
          subtext="Total logistics expense"
          delay={0}
          variants={item}
        />
        <ResultCard 
          icon={<Clock className="w-5 h-5 text-blue-400" />}
          label="Estimated Duration"
          value={`${data.duration} hrs`}
          subtext="Port to port transit"
          delay={0.1}
          variants={item}
        />
        <ResultCard 
          icon={<ShieldCheck className="w-5 h-5 text-purple-400" />}
          label="Reliability Score"
          value={`${Math.round(data.reliability * 100)}%`}
          subtext="On-time probability"
          delay={0.2}
          variants={item}
        />
        <ResultCard 
          icon={<Leaf className="w-5 h-5 text-green-400" />}
          label="Carbon Emissions"
          value={`${data.carbon} kg`}
          subtext="CO2 equivalent footprint"
          delay={0.3}
          variants={item}
        />
      </motion.div>

      <motion.div 
        initial={{ opacity: 0, scale: 0.95 }}
        animate={{ opacity: 1, scale: 1 }}
        transition={{ delay: 0.6, duration: 0.4 }}
        className="mt-8 p-6 rounded-xl bg-gradient-to-br from-primary/10 to-accent/10 border border-white/5 relative overflow-hidden"
      >
        <div className="absolute top-0 right-0 w-32 h-32 bg-primary/20 blur-[50px] -z-10 rounded-full translate-x-1/2 -translate-y-1/2" />
        <h3 className="font-semibold mb-2">Recommendation Summary</h3>
        <p className="text-sm text-foreground/80 leading-relaxed">
          Based on our ensemble models (XGBoost, Random Forest, and LightGBM), the recommended {data.routeType} route offers the optimal balance between cost efficiency and timely delivery. 
          The reliability score of {Math.round(data.reliability * 100)}% indicates a strong probability of avoiding disruptions.
        </p>
      </motion.div>
    </div>
  );
}

function ResultCard({ icon, label, value, subtext, variants, delay }: any) {
  return (
    <motion.div variants={variants} className="bg-black/30 border border-white/5 p-5 rounded-xl hover:bg-white/[0.03] transition-colors group">
      <div className="flex items-start gap-4">
        <div className="p-3 bg-white/5 rounded-lg group-hover:scale-110 transition-transform">
          {icon}
        </div>
        <div>
          <p className="text-xs font-medium text-white/50 uppercase tracking-wider mb-1">{label}</p>
          <p className="text-2xl font-bold tracking-tight mb-1">{value}</p>
          <p className="text-xs text-white/40">{subtext}</p>
        </div>
      </div>
    </motion.div>
  );
}
