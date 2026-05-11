import { Package, AlertTriangle, TrendingUp, DollarSign } from 'lucide-react';

export default function Dashboard() {
  const stats = [
    { name: 'Total Products', value: '2,405', icon: Package, change: '+12%', changeType: 'positive' },
    { name: 'Critical Stock', value: '14', icon: AlertTriangle, change: '-2', changeType: 'positive' },
    { name: 'Avg. Daily Sales', value: '450', icon: TrendingUp, change: '+5.4%', changeType: 'positive' },
    { name: 'Est. Revenue', value: '$12,450', icon: DollarSign, change: '+2.1%', changeType: 'positive' },
  ];

  return (
    <div className="flex flex-col gap-6 p-8">
      <div className="flex flex-col gap-2">
        <h1 className="text-3xl font-bold tracking-tight text-white">Dashboard Overview</h1>
        <p className="text-slate-400">Welcome back, here is your inventory summary for today.</p>
      </div>

      <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-4">
        {stats.map((stat) => {
          const Icon = stat.icon;
          return (
            <div
              key={stat.name}
              className="relative overflow-hidden rounded-2xl bg-slate-900 border border-slate-800 p-6 shadow-lg shadow-slate-950/50 transition-all hover:-translate-y-1 hover:shadow-indigo-500/10 hover:border-slate-700 group"
            >
              <div className="absolute top-0 right-0 p-4 opacity-10 transition-opacity group-hover:opacity-20">
                <Icon className="h-16 w-16 text-indigo-400" />
              </div>
              <div className="relative flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium text-slate-400">{stat.name}</p>
                  <p className="mt-2 text-3xl font-bold text-white tracking-tight">{stat.value}</p>
                </div>
                <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-slate-800/50 text-indigo-400 border border-slate-700 group-hover:bg-indigo-500/10 group-hover:border-indigo-500/30 transition-colors">
                  <Icon className="h-6 w-6" />
                </div>
              </div>
              <div className="mt-4 flex items-center text-sm">
                <span className={stat.changeType === 'positive' ? 'text-emerald-400 font-medium' : 'text-red-400 font-medium'}>
                  {stat.change}
                </span>
                <span className="ml-2 text-slate-500">vs last month</span>
              </div>
            </div>
          );
        })}
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2 mt-2">
        {/* Recent Alerts */}
        <div className="rounded-2xl bg-slate-900 border border-slate-800 p-6 shadow-lg">
          <div className="mb-4 flex items-center justify-between">
            <h2 className="text-xl font-semibold text-white">Recent Alerts</h2>
            <button className="text-sm font-medium text-indigo-400 hover:text-indigo-300">View all</button>
          </div>
          <div className="space-y-4">
            {[
              { title: 'Stockout Risk: Widget A', desc: 'Estimated stockout in 2 days.', time: '2 hours ago', type: 'critical' },
              { title: 'Reorder Reminder', desc: 'Time to reorder Premium Cables.', time: '5 hours ago', type: 'warning' },
              { title: 'Inventory Arrival', desc: 'Shipment #4023 has been received.', time: '1 day ago', type: 'info' },
            ].map((alert, idx) => (
              <div key={idx} className="flex gap-4 p-3 rounded-xl border border-slate-800/50 bg-slate-950/50 hover:border-slate-700 transition-colors">
                <div className="mt-1">
                  {alert.type === 'critical' ? (
                    <AlertTriangle className="h-5 w-5 text-red-400" />
                  ) : alert.type === 'warning' ? (
                    <AlertTriangle className="h-5 w-5 text-amber-400" />
                  ) : (
                    <Package className="h-5 w-5 text-indigo-400" />
                  )}
                </div>
                <div className="flex-1">
                  <h3 className="text-sm font-medium text-slate-200">{alert.title}</h3>
                  <p className="text-sm text-slate-400 mt-1">{alert.desc}</p>
                </div>
                <div className="text-xs text-slate-500">{alert.time}</div>
              </div>
            ))}
          </div>
        </div>

        {/* Quick Actions */}
        <div className="rounded-2xl bg-slate-900 border border-slate-800 p-6 shadow-lg">
          <h2 className="mb-4 text-xl font-semibold text-white">Quick Actions</h2>
          <div className="grid grid-cols-2 gap-4">
            <a href="/predict" className="group flex flex-col items-center justify-center gap-3 rounded-xl border border-indigo-500/20 bg-indigo-500/10 p-6 text-center hover:bg-indigo-500/20 hover:border-indigo-500/40 transition-all">
              <TrendingUp className="h-8 w-8 text-indigo-400 group-hover:scale-110 transition-transform" />
              <div>
                <h3 className="font-medium text-indigo-300">Run Prediction</h3>
                <p className="text-xs text-indigo-400/70 mt-1">Forecast future demand</p>
              </div>
            </a>
            <a href="/inventory" className="group flex flex-col items-center justify-center gap-3 rounded-xl border border-slate-700 bg-slate-800/50 p-6 text-center hover:bg-slate-800 hover:border-slate-600 transition-all">
              <Package className="h-8 w-8 text-slate-400 group-hover:scale-110 transition-transform group-hover:text-slate-300" />
              <div>
                <h3 className="font-medium text-slate-300">Manage Inventory</h3>
                <p className="text-xs text-slate-500 mt-1">View & update stock</p>
              </div>
            </a>
          </div>
        </div>
      </div>
    </div>
  );
}
