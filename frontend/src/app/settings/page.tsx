"use client";

import { motion } from "framer-motion";
import { Settings as SettingsIcon, Bell, Shield, Database, Layout } from "lucide-react";

export default function Settings() {
  return (
    <div className="flex flex-col gap-8 pb-12">
      <div className="flex flex-col gap-2">
        <h1 className="text-4xl font-extrabold tracking-tight">
          Platform <span className="text-gradient">Settings</span>
        </h1>
        <p className="text-foreground/60 max-w-2xl">
          Manage your account preferences, notifications, and API integrations.
        </p>
      </div>

      <motion.div 
        className="glass-card rounded-2xl p-8"
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
      >
        <div className="grid grid-cols-1 md:grid-cols-4 gap-8">
          <div className="col-span-1 space-y-2">
            <SettingNav active={true} icon={<Layout className="w-4 h-4" />} label="General" />
            <SettingNav active={false} icon={<Bell className="w-4 h-4" />} label="Notifications" />
            <SettingNav active={false} icon={<Database className="w-4 h-4" />} label="Data & Models" />
            <SettingNav active={false} icon={<Shield className="w-4 h-4" />} label="Security" />
          </div>
          
          <div className="col-span-1 md:col-span-3">
            <div className="space-y-6">
              <h2 className="text-xl font-semibold flex items-center gap-2 border-b border-border/50 pb-4">
                <SettingsIcon className="w-5 h-5 text-primary" />
                General Preferences
              </h2>
              
              <div className="space-y-4 max-w-lg">
                <div className="space-y-2">
                  <label className="text-sm font-medium text-foreground/80">Default Optimization Metric</label>
                  <select className="w-full bg-black/20 border border-white/10 rounded-lg px-4 py-2 text-sm">
                    <option>Balanced (Cost & Time)</option>
                    <option>Lowest Cost</option>
                    <option>Fastest Duration</option>
                    <option>Most Reliable</option>
                    <option>Eco-Friendly (Low Carbon)</option>
                  </select>
                </div>
                
                <div className="space-y-2">
                  <label className="text-sm font-medium text-foreground/80">Currency</label>
                  <select className="w-full bg-black/20 border border-white/10 rounded-lg px-4 py-2 text-sm">
                    <option>USD ($)</option>
                    <option>EUR (€)</option>
                    <option>GBP (£)</option>
                  </select>
                </div>
              </div>
            </div>
          </div>
        </div>
      </motion.div>
    </div>
  );
}

function SettingNav({ active, icon, label }: any) {
  return (
    <button className={`w-full flex items-center gap-3 px-4 py-2.5 rounded-lg text-sm font-medium transition-colors ${active ? "bg-primary/20 text-primary" : "text-foreground/60 hover:bg-white/5 hover:text-foreground"}`}>
      {icon}
      {label}
    </button>
  );
}
