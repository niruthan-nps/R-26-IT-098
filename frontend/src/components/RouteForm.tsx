"use client";

import { useState } from "react";
import { Loader2 } from "lucide-react";

interface RouteFormProps {
  onSubmit: (data: any) => void;
  isLoading: boolean;
}

export function RouteForm({ onSubmit, isLoading }: RouteFormProps) {
  const [formData, setFormData] = useState({
    origin: "",
    destination: "",
    weight: "",
    priority: "normal",
  });

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onSubmit(formData);
  };

  const inputClasses = "w-full bg-black/20 border border-white/10 rounded-lg px-4 py-3 text-sm focus:outline-none focus:ring-2 focus:ring-primary/50 transition-all placeholder:text-white/20";
  const labelClasses = "block text-xs font-medium text-white/60 mb-1.5 uppercase tracking-wider";

  return (
    <form onSubmit={handleSubmit} className="space-y-5">
      <div className="space-y-4">
        <div>
          <label className={labelClasses}>Origin City</label>
          <input
            type="text"
            required
            placeholder="e.g. New York, NY"
            className={inputClasses}
            value={formData.origin}
            onChange={(e) => setFormData({ ...formData, origin: e.target.value })}
          />
        </div>

        <div>
          <label className={labelClasses}>Destination City</label>
          <input
            type="text"
            required
            placeholder="e.g. Los Angeles, CA"
            className={inputClasses}
            value={formData.destination}
            onChange={(e) => setFormData({ ...formData, destination: e.target.value })}
          />
        </div>

        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className={labelClasses}>Weight (kg)</label>
            <input
              type="number"
              required
              placeholder="0.0"
              className={inputClasses}
              value={formData.weight}
              onChange={(e) => setFormData({ ...formData, weight: e.target.value })}
            />
          </div>
          <div>
            <label className={labelClasses}>Priority</label>
            <select
              className={inputClasses + " appearance-none"}
              value={formData.priority}
              onChange={(e) => setFormData({ ...formData, priority: e.target.value })}
            >
              <option value="low">Low (Eco)</option>
              <option value="normal">Normal</option>
              <option value="high">High (Express)</option>
            </select>
          </div>
        </div>
      </div>

      <button
        type="submit"
        disabled={isLoading}
        className="w-full relative overflow-hidden group bg-primary hover:bg-primary/90 text-primary-foreground font-semibold py-3.5 px-4 rounded-xl transition-all disabled:opacity-70 disabled:cursor-not-allowed mt-4"
      >
        <div className="absolute inset-0 w-full h-full bg-gradient-to-r from-transparent via-white/20 to-transparent -translate-x-full group-hover:animate-[shimmer_1.5s_infinite]" />
        {isLoading ? (
          <span className="flex items-center justify-center gap-2">
            <Loader2 className="w-5 h-5 animate-spin" />
            Analyzing Routes...
          </span>
        ) : (
          "Predict Optimal Route"
        )}
      </button>
    </form>
  );
}
