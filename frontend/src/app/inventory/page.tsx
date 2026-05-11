import { Search, Filter, MoreVertical, AlertCircle, ArrowRight, Package } from 'lucide-react';
import Link from 'next/link';

export default function Inventory() {
  const inventory = [
    { id: '1', name: 'Widget A (Premium)', category: 'Electronics', stock: 15, avgSales: 12.5, status: 'CRITICAL', statusColor: 'text-red-400 bg-red-400/10 border-red-400/20' },
    { id: '2', name: 'Standard Cable 2m', category: 'Accessories', stock: 145, avgSales: 8.2, status: 'MEDIUM', statusColor: 'text-amber-400 bg-amber-400/10 border-amber-400/20' },
    { id: '3', name: 'Bluetooth Earbuds', category: 'Audio', stock: 42, avgSales: 5.1, status: 'HIGH', statusColor: 'text-orange-400 bg-orange-400/10 border-orange-400/20' },
    { id: '4', name: 'Wireless Mouse', category: 'Accessories', stock: 320, avgSales: 15.4, status: 'LOW', statusColor: 'text-emerald-400 bg-emerald-400/10 border-emerald-400/20' },
    { id: '5', name: 'USB-C Adapter', category: 'Accessories', stock: 8, avgSales: 4.5, status: 'CRITICAL', statusColor: 'text-red-400 bg-red-400/10 border-red-400/20' },
    { id: '6', name: 'Monitor Stand', category: 'Furniture', stock: 65, avgSales: 2.1, status: 'LOW', statusColor: 'text-emerald-400 bg-emerald-400/10 border-emerald-400/20' },
  ];

  return (
    <div className="flex flex-col gap-6 p-8 h-full">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold tracking-tight text-white">Inventory Management</h1>
          <p className="text-slate-400 mt-1">View current stock levels and run predictions.</p>
        </div>
        <button className="rounded-lg bg-indigo-600 px-4 py-2 text-sm font-semibold text-white shadow-lg shadow-indigo-500/30 hover:bg-indigo-500 transition-colors">
          Add Product
        </button>
      </div>

      {/* Filters and Search */}
      <div className="flex items-center gap-4">
        <div className="relative flex-1 max-w-md">
          <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-500" />
          <input
            type="text"
            placeholder="Search products..."
            className="h-10 w-full rounded-lg border border-slate-800 bg-slate-900/50 pl-10 pr-4 text-sm text-white placeholder:text-slate-500 focus:border-indigo-500 focus:outline-none focus:ring-1 focus:ring-indigo-500 transition-all"
          />
        </div>
        <button className="flex h-10 items-center gap-2 rounded-lg border border-slate-800 bg-slate-900 px-4 text-sm font-medium text-slate-300 hover:bg-slate-800 transition-colors">
          <Filter className="h-4 w-4" />
          Filters
        </button>
      </div>

      {/* Inventory Table */}
      <div className="rounded-2xl border border-slate-800 bg-slate-900 overflow-hidden shadow-xl flex-1 flex flex-col">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm text-slate-300">
            <thead className="border-b border-slate-800 bg-slate-950/50 text-xs uppercase text-slate-500">
              <tr>
                <th scope="col" className="px-6 py-4 font-semibold tracking-wider">Product</th>
                <th scope="col" className="px-6 py-4 font-semibold tracking-wider">Category</th>
                <th scope="col" className="px-6 py-4 font-semibold tracking-wider text-right">Current Stock</th>
                <th scope="col" className="px-6 py-4 font-semibold tracking-wider text-right">Avg Daily Sales</th>
                <th scope="col" className="px-6 py-4 font-semibold tracking-wider text-center">Status</th>
                <th scope="col" className="px-6 py-4 font-semibold tracking-wider text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/50">
              {inventory.map((item) => (
                <tr key={item.id} className="hover:bg-slate-800/30 transition-colors">
                  <td className="px-6 py-4 font-medium text-white">
                    <div className="flex items-center gap-3">
                      <div className="h-10 w-10 rounded-lg bg-slate-800 flex items-center justify-center text-slate-400">
                        <Package className="h-5 w-5" />
                      </div>
                      {item.name}
                    </div>
                  </td>
                  <td className="px-6 py-4 text-slate-400">{item.category}</td>
                  <td className="px-6 py-4 text-right">
                    <span className="font-medium text-slate-200">{item.stock}</span>
                  </td>
                  <td className="px-6 py-4 text-right text-slate-400">
                    {item.avgSales}
                  </td>
                  <td className="px-6 py-4">
                    <div className="flex justify-center">
                      <span className={`inline-flex items-center gap-1.5 rounded-full px-2.5 py-1 text-xs font-medium border ${item.statusColor}`}>
                        {item.status === 'CRITICAL' && <AlertCircle className="h-3.5 w-3.5" />}
                        {item.status}
                      </span>
                    </div>
                  </td>
                  <td className="px-6 py-4 text-right">
                    <div className="flex justify-end gap-2">
                      <Link 
                        href={`/predict?stock=${item.stock}&avg=${item.avgSales}`}
                        className="flex items-center gap-1.5 rounded bg-indigo-500/10 px-3 py-1.5 text-xs font-medium text-indigo-400 hover:bg-indigo-500/20 transition-colors"
                      >
                        Predict
                        <ArrowRight className="h-3 w-3" />
                      </Link>
                      <button className="rounded p-1.5 text-slate-500 hover:bg-slate-800 hover:text-slate-300 transition-colors">
                        <MoreVertical className="h-4 w-4" />
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
