import React, { useState, useEffect } from 'react';
import { PlusCircle, TrendingUp, TrendingDown, BarChart3, Calendar, DollarSign, Target, AlertCircle } from 'lucide-react';

const TradingJournalApp = () => {
  const [trades, setTrades] = useState([]);
  const [showForm, setShowForm] = useState(false);
  const [view, setView] = useState('dashboard');
  const [loading, setLoading] = useState(true);
  
  const [formData, setFormData] = useState({
    date: new Date().toISOString().split('T')[0],
    time: new Date().toTimeString().slice(0, 5),
    instrument: '',
    strikePrice: '',
    optionType: 'CE',
    tradeType: 'Buy',
    entryPrice: '',
    exitPrice: '',
    quantity: '',
    strategy: '',
    entryReason: '',
    mistakes: '',
    slHit: 'No',
    targetAchieved: 'No',
    screenshot: null
  });

  useEffect(() => {
    loadTrades();
  }, []);

  const loadTrades = async () => {
    try {
      const result = await window.storage.get('trading-journal-trades');
      if (result && result.value) {
        setTrades(JSON.parse(result.value));
      }
    } catch (error) {
      console.log('No existing trades found');
    } finally {
      setLoading(false);
    }
  };

  const saveTrades = async (newTrades) => {
    try {
      await window.storage.set('trading-journal-trades', JSON.stringify(newTrades));
    } catch (error) {
      console.error('Error saving trades:', error);
    }
  };

  const calculatePL = (entry, exit, qty, type) => {
    const e = parseFloat(entry) || 0;
    const ex = parseFloat(exit) || 0;
    const q = parseFloat(qty) || 0;
    
    if (type === 'Buy') {
      return (ex - e) * q;
    } else {
      return (e - ex) * q;
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    const pl = calculatePL(formData.entryPrice, formData.exitPrice, formData.quantity, formData.tradeType);
    
    const newTrade = {
      id: Date.now(),
      ...formData,
      pl: pl,
      timestamp: new Date().toISOString()
    };

    const updatedTrades = [newTrade, ...trades];
    setTrades(updatedTrades);
    await saveTrades(updatedTrades);
    
    setFormData({
      date: new Date().toISOString().split('T')[0],
      time: new Date().toTimeString().slice(0, 5),
      instrument: '',
      strikePrice: '',
      optionType: 'CE',
      tradeType: 'Buy',
      entryPrice: '',
      exitPrice: '',
      quantity: '',
      strategy: '',
      entryReason: '',
      mistakes: '',
      slHit: 'No',
      targetAchieved: 'No',
      screenshot: null
    });
    
    setShowForm(false);
  };

  const handleFileUpload = (e) => {
    const file = e.target.files[0];
    if (file) {
      const reader = new FileReader();
      reader.onloadend = () => {
        setFormData({ ...formData, screenshot: reader.result });
      };
      reader.readAsDataURL(file);
    }
  };

  const deleteTrade = async (id) => {
    const updatedTrades = trades.filter(t => t.id !== id);
    setTrades(updatedTrades);
    await saveTrades(updatedTrades);
  };

  const stats = {
    totalTrades: trades.length,
    totalPL: trades.reduce((sum, t) => sum + (t.pl || 0), 0),
    winningTrades: trades.filter(t => (t.pl || 0) > 0).length,
    losingTrades: trades.filter(t => (t.pl || 0) < 0).length,
    winRate: trades.length > 0 ? ((trades.filter(t => (t.pl || 0) > 0).length / trades.length) * 100).toFixed(2) : 0,
    bestTrade: trades.length > 0 ? Math.max(...trades.map(t => t.pl || 0)) : 0,
    worstTrade: trades.length > 0 ? Math.min(...trades.map(t => t.pl || 0)) : 0
  };

  const getTimeBreakdown = (period) => {
    const now = new Date();
    let filtered = [];
    
    if (period === 'daily') {
      filtered = trades.filter(t => {
        const tradeDate = new Date(t.date);
        return tradeDate.toDateString() === now.toDateString();
      });
    } else if (period === 'weekly') {
      const weekAgo = new Date(now.getTime() - 7 * 24 * 60 * 60 * 1000);
      filtered = trades.filter(t => new Date(t.date) >= weekAgo);
    } else if (period === 'monthly') {
      filtered = trades.filter(t => {
        const tradeDate = new Date(t.date);
        return tradeDate.getMonth() === now.getMonth() && tradeDate.getFullYear() === now.getFullYear();
      });
    }
    
    return {
      trades: filtered.length,
      pl: filtered.reduce((sum, t) => sum + (t.pl || 0), 0)
    };
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-900 flex items-center justify-center">
        <div className="text-white text-xl">Loading...</div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-900 text-white p-4">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="flex justify-between items-center mb-6">
          <h1 className="text-3xl font-bold">Trading Journal</h1>
          <button
            onClick={() => setShowForm(!showForm)}
            className="bg-blue-600 hover:bg-blue-700 px-6 py-2 rounded-lg flex items-center gap-2 transition"
          >
            <PlusCircle size={20} />
            Add Trade
          </button>
        </div>

        {/* Navigation */}
        <div className="flex gap-4 mb-6">
          <button
            onClick={() => setView('dashboard')}
            className={`px-4 py-2 rounded-lg transition ${view === 'dashboard' ? 'bg-blue-600' : 'bg-gray-800 hover:bg-gray-700'}`}
          >
            Dashboard
          </button>
          <button
            onClick={() => setView('trades')}
            className={`px-4 py-2 rounded-lg transition ${view === 'trades' ? 'bg-blue-600' : 'bg-gray-800 hover:bg-gray-700'}`}
          >
            All Trades
          </button>
        </div>

        {/* Add Trade Form */}
        {showForm && (
          <div className="bg-gray-800 rounded-lg p-6 mb-6">
            <h2 className="text-xl font-bold mb-4">New Trade Entry</h2>
            <form onSubmit={handleSubmit} className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm mb-2">Date</label>
                <input
                  type="date"
                  required
                  value={formData.date}
                  onChange={(e) => setFormData({ ...formData, date: e.target.value })}
                  className="w-full bg-gray-700 rounded px-3 py-2"
                />
              </div>
              
              <div>
                <label className="block text-sm mb-2">Time</label>
                <input
                  type="time"
                  required
                  value={formData.time}
                  onChange={(e) => setFormData({ ...formData, time: e.target.value })}
                  className="w-full bg-gray-700 rounded px-3 py-2"
                />
              </div>

              <div>
                <label className="block text-sm mb-2">Instrument</label>
                <input
                  type="text"
                  required
                  placeholder="Nifty / BankNifty / Stock"
                  value={formData.instrument}
                  onChange={(e) => setFormData({ ...formData, instrument: e.target.value })}
                  className="w-full bg-gray-700 rounded px-3 py-2"
                />
              </div>

              <div>
                <label className="block text-sm mb-2">Strike Price</label>
                <input
                  type="number"
                  required
                  placeholder="26300"
                  value={formData.strikePrice}
                  onChange={(e) => setFormData({ ...formData, strikePrice: e.target.value })}
                  className="w-full bg-gray-700 rounded px-3 py-2"
                />
              </div>

              <div>
                <label className="block text-sm mb-2">Option Type</label>
                <select
                  value={formData.optionType}
                  onChange={(e) => setFormData({ ...formData, optionType: e.target.value })}
                  className="w-full bg-gray-700 rounded px-3 py-2"
                >
                  <option value="CE">Call (CE)</option>
                  <option value="PE">Put (PE)</option>
                </select>
              </div>

              <div>
                <label className="block text-sm mb-2">Trade Type</label>
                <select
                  value={formData.tradeType}
                  onChange={(e) => setFormData({ ...formData, tradeType: e.target.value })}
                  className="w-full bg-gray-700 rounded px-3 py-2"
                >
                  <option value="Buy">Buy</option>
                  <option value="Sell">Sell</option>
                </select>
              </div>

              <div>
                <label className="block text-sm mb-2">Entry Price</label>
                <input
                  type="number"
                  step="0.01"
                  required
                  placeholder="120.50"
                  value={formData.entryPrice}
                  onChange={(e) => setFormData({ ...formData, entryPrice: e.target.value })}
                  className="w-full bg-gray-700 rounded px-3 py-2"
                />
              </div>

              <div>
                <label className="block text-sm mb-2">Exit Price</label>
                <input
                  type="number"
                  step="0.01"
                  required
                  placeholder="150.00"
                  value={formData.exitPrice}
                  onChange={(e) => setFormData({ ...formData, exitPrice: e.target.value })}
                  className="w-full bg-gray-700 rounded px-3 py-2"
                />
              </div>

              <div>
                <label className="block text-sm mb-2">Quantity</label>
                <input
                  type="number"
                  required
                  placeholder="50"
                  value={formData.quantity}
                  onChange={(e) => setFormData({ ...formData, quantity: e.target.value })}
                  className="w-full bg-gray-700 rounded px-3 py-2"
                />
              </div>

              <div>
                <label className="block text-sm mb-2">Strategy</label>
                <input
                  type="text"
                  placeholder="Scalping / Breakout / Swing"
                  value={formData.strategy}
                  onChange={(e) => setFormData({ ...formData, strategy: e.target.value })}
                  className="w-full bg-gray-700 rounded px-3 py-2"
                />
              </div>

              <div>
                <label className="block text-sm mb-2">Stop Loss Hit?</label>
                <select
                  value={formData.slHit}
                  onChange={(e) => setFormData({ ...formData, slHit: e.target.value })}
                  className="w-full bg-gray-700 rounded px-3 py-2"
                >
                  <option value="No">No</option>
                  <option value="Yes">Yes</option>
                </select>
              </div>

              <div>
                <label className="block text-sm mb-2">Target Achieved?</label>
                <select
                  value={formData.targetAchieved}
                  onChange={(e) => setFormData({ ...formData, targetAchieved: e.target.value })}
                  className="w-full bg-gray-700 rounded px-3 py-2"
                >
                  <option value="No">No</option>
                  <option value="Yes">Yes</option>
                </select>
              </div>

              <div className="md:col-span-2">
                <label className="block text-sm mb-2">Entry Reason</label>
                <textarea
                  placeholder="Why did you take this trade?"
                  value={formData.entryReason}
                  onChange={(e) => setFormData({ ...formData, entryReason: e.target.value })}
                  className="w-full bg-gray-700 rounded px-3 py-2 h-20"
                />
              </div>

              <div className="md:col-span-2">
                <label className="block text-sm mb-2">Mistakes / Lessons</label>
                <textarea
                  placeholder="What went wrong? What did you learn?"
                  value={formData.mistakes}
                  onChange={(e) => setFormData({ ...formData, mistakes: e.target.value })}
                  className="w-full bg-gray-700 rounded px-3 py-2 h-20"
                />
              </div>

              <div className="md:col-span-2">
                <label className="block text-sm mb-2">Screenshot (Chart)</label>
                <input
                  type="file"
                  accept="image/*"
                  onChange={handleFileUpload}
                  className="w-full bg-gray-700 rounded px-3 py-2"
                />
                {formData.screenshot && (
                  <img src={formData.screenshot} alt="Preview" className="mt-2 max-h-40 rounded" />
                )}
              </div>

              <div className="md:col-span-2 flex gap-4">
                <button
                  type="submit"
                  className="bg-green-600 hover:bg-green-700 px-6 py-2 rounded-lg transition flex-1"
                >
                  Save Trade
                </button>
                <button
                  type="button"
                  onClick={() => setShowForm(false)}
                  className="bg-gray-600 hover:bg-gray-700 px-6 py-2 rounded-lg transition"
                >
                  Cancel
                </button>
              </div>
            </form>
          </div>
        )}

        {/* Dashboard View */}
        {view === 'dashboard' && (
          <div>
            {/* Stats Cards */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
              <div className="bg-gray-800 rounded-lg p-4">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-gray-400 text-sm">Total Trades</p>
                    <p className="text-2xl font-bold">{stats.totalTrades}</p>
                  </div>
                  <BarChart3 className="text-blue-500" size={32} />
                </div>
              </div>

              <div className="bg-gray-800 rounded-lg p-4">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-gray-400 text-sm">Win Rate</p>
                    <p className="text-2xl font-bold">{stats.winRate}%</p>
                  </div>
                  <Target className="text-green-500" size={32} />
                </div>
              </div>

              <div className="bg-gray-800 rounded-lg p-4">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-gray-400 text-sm">Total P&L</p>
                    <p className={`text-2xl font-bold ${stats.totalPL >= 0 ? 'text-green-500' : 'text-red-500'}`}>
                      ₹{stats.totalPL.toFixed(2)}
                    </p>
                  </div>
                  <DollarSign className={stats.totalPL >= 0 ? 'text-green-500' : 'text-red-500'} size={32} />
                </div>
              </div>

              <div className="bg-gray-800 rounded-lg p-4">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-gray-400 text-sm">W / L</p>
                    <p className="text-2xl font-bold">
                      <span className="text-green-500">{stats.winningTrades}</span>
                      {' / '}
                      <span className="text-red-500">{stats.losingTrades}</span>
                    </p>
                  </div>
                  <TrendingUp className="text-green-500" size={32} />
                </div>
              </div>
            </div>

            {/* Best/Worst Trades */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-6">
              <div className="bg-gray-800 rounded-lg p-4">
                <h3 className="text-lg font-bold mb-2 flex items-center gap-2">
                  <TrendingUp className="text-green-500" />
                  Best Trade
                </h3>
                <p className="text-3xl font-bold text-green-500">₹{stats.bestTrade.toFixed(2)}</p>
              </div>

              <div className="bg-gray-800 rounded-lg p-4">
                <h3 className="text-lg font-bold mb-2 flex items-center gap-2">
                  <TrendingDown className="text-red-500" />
                  Worst Trade
                </h3>
                <p className="text-3xl font-bold text-red-500">₹{stats.worstTrade.toFixed(2)}</p>
              </div>
            </div>

            {/* Time Breakdown */}
            <div className="bg-gray-800 rounded-lg p-6">
              <h3 className="text-xl font-bold mb-4 flex items-center gap-2">
                <Calendar size={24} />
                Performance Breakdown
              </h3>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                {['daily', 'weekly', 'monthly'].map(period => {
                  const data = getTimeBreakdown(period);
                  return (
                    <div key={period} className="bg-gray-700 rounded-lg p-4">
                      <p className="text-gray-400 text-sm capitalize mb-2">{period}</p>
                      <p className="text-lg">Trades: <span className="font-bold">{data.trades}</span></p>
                      <p className="text-lg">
                        P&L: <span className={`font-bold ${data.pl >= 0 ? 'text-green-500' : 'text-red-500'}`}>
                          ₹{data.pl.toFixed(2)}
                        </span>
                      </p>
                    </div>
                  );
                })}
              </div>
            </div>
          </div>
        )}

        {/* All Trades View */}
        {view === 'trades' && (
          <div className="space-y-4">
            {trades.length === 0 ? (
              <div className="bg-gray-800 rounded-lg p-8 text-center">
                <AlertCircle className="mx-auto mb-4 text-gray-500" size={48} />
                <p className="text-gray-400">No trades recorded yet. Add your first trade!</p>
              </div>
            ) : (
              trades.map(trade => (
                <div key={trade.id} className="bg-gray-800 rounded-lg p-4">
                  <div className="flex justify-between items-start mb-3">
                    <div>
                      <h3 className="text-xl font-bold">
                        {trade.instrument} {trade.strikePrice} {trade.optionType}
                      </h3>
                      <p className="text-gray-400 text-sm">
                        {trade.date} at {trade.time} | {trade.tradeType}
                      </p>
                    </div>
                    <div className="text-right">
                      <p className={`text-2xl font-bold ${trade.pl >= 0 ? 'text-green-500' : 'text-red-500'}`}>
                        {trade.pl >= 0 ? '+' : ''}₹{trade.pl.toFixed(2)}
                      </p>
                      <button
                        onClick={() => deleteTrade(trade.id)}
                        className="text-red-500 text-sm hover:text-red-400 mt-2"
                      >
                        Delete
                      </button>
                    </div>
                  </div>

                  <div className="grid grid-cols-2 md:grid-cols-4 gap-3 text-sm mb-3">
                    <div>
                      <p className="text-gray-400">Entry</p>
                      <p className="font-semibold">₹{trade.entryPrice}</p>
                    </div>
                    <div>
                      <p className="text-gray-400">Exit</p>
                      <p className="font-semibold">₹{trade.exitPrice}</p>
                    </div>
                    <div>
                      <p className="text-gray-400">Quantity</p>
                      <p className="font-semibold">{trade.quantity}</p>
                    </div>
                    <div>
                      <p className="text-gray-400">Strategy</p>
                      <p className="font-semibold">{trade.strategy || 'N/A'}</p>
                    </div>
                  </div>

                  <div className="flex gap-4 text-sm mb-3">
                    <span className={`px-3 py-1 rounded ${trade.slHit === 'Yes' ? 'bg-red-900 text-red-200' : 'bg-gray-700'}`}>
                      SL: {trade.slHit}
                    </span>
                    <span className={`px-3 py-1 rounded ${trade.targetAchieved === 'Yes' ? 'bg-green-900 text-green-200' : 'bg-gray-700'}`}>
                      Target: {trade.targetAchieved}
                    </span>
                  </div>

                  {trade.entryReason && (
                    <div className="mb-2">
                      <p className="text-gray-400 text-sm">Entry Reason:</p>
                      <p className="text-sm">{trade.entryReason}</p>
                    </div>
                  )}

                  {trade.mistakes && (
                    <div className="mb-2">
                      <p className="text-gray-400 text-sm">Mistakes/Lessons:</p>
                      <p className="text-sm">{trade.mistakes}</p>
                    </div>
                  )}

                  {trade.screenshot && (
                    <div className="mt-3">
                      <img src={trade.screenshot} alt="Trade chart" className="rounded max-h-60 object-contain" />
                    </div>
                  )}
                </div>
              ))
            )}
          </div>
        )}
      </div>
    </div>
  );
};

export default TradingJournalApp;
