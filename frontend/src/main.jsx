import React, { useEffect, useState } from 'react';
import { createRoot } from 'react-dom/client';
import { LineChart, Line, XAxis, YAxis, Tooltip, CartesianGrid, ResponsiveContainer, BarChart, Bar } from 'recharts';
import { TrendingUp, Activity, AlertTriangle, RefreshCw } from 'lucide-react';
import './style.css';

const API = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000';

function App(){
  const [ticker,setTicker]=useState('DEMO');
  const [days,setDays]=useState(252);
  const [loading,setLoading]=useState(false);
  const [result,setResult]=useState(null);
  const [error,setError]=useState('');

  async function load(symbol=ticker){
    try{
      setLoading(true); setError('');
      const res = await fetch(`${API}/api/analyze/${symbol}?days=${days}`);
      if(!res.ok) throw new Error('Backend request failed');
      setResult(await res.json());
    }catch(e){ setError(e.message + '. Make sure FastAPI is running on port 8000.'); }
    finally{ setLoading(false); }
  }

  async function refresh(){
    try{
      setLoading(true); setError('');
      await fetch(`${API}/api/refresh`, {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({ticker, start:'2023-01-01', use_yfinance:ticker !== 'DEMO'})});
      await load();
    }catch(e){ setError(e.message); } finally{ setLoading(false); }
  }

  useEffect(()=>{ load('DEMO'); },[]);
  const summary = result?.summary;
  const data = result?.data || [];
  const returnData = data.map(r=>({...r, daily_return_pct: Number((r.daily_return*100).toFixed(3))}));

  return <div className="app">
    <header className="hero">
      <div>
        <p className="eyebrow">Python + FastAPI + React</p>
        <h1>Stock Market Data Analyzer</h1>
        <p>Analyze price trends, moving averages, daily returns, volatility and generate reports. Educational project only — not financial advice.</p>
      </div>
      <div className="controls">
        <input value={ticker} onChange={e=>setTicker(e.target.value.toUpperCase())} placeholder="AAPL"/>
        <select value={days} onChange={e=>setDays(Number(e.target.value))}>
          <option value="90">90 Days</option><option value="180">180 Days</option><option value="252">252 Days</option>
        </select>
        <button onClick={()=>load()} disabled={loading}><Activity size={18}/> Analyze</button>
        <button onClick={refresh} disabled={loading} className="secondary"><RefreshCw size={18}/> Refresh</button>
      </div>
    </header>

    {error && <div className="error"><AlertTriangle size={18}/>{error}</div>}
    {loading && <div className="loading">Loading analysis...</div>}

    {summary && <section className="grid cards">
      <Metric title="Ticker" value={summary.ticker}/><Metric title="Trend" value={summary.trend}/><Metric title="Total Return" value={`${summary.total_return_pct}%`}/><Metric title="Volatility" value={`${summary.volatility_pct}%`}/><Metric title="Highest Close" value={summary.highest_close}/><Metric title="Lowest Close" value={summary.lowest_close}/>
    </section>}

    <section className="panel">
      <h2><TrendingUp size={20}/> Price Trend with Moving Averages</h2>
      <ResponsiveContainer width="100%" height={360}>
        <LineChart data={data}><CartesianGrid strokeDasharray="3 3"/><XAxis dataKey="date"/><YAxis domain={['auto','auto']}/><Tooltip/>
          <Line type="monotone" dataKey="close" strokeWidth={2} dot={false}/><Line type="monotone" dataKey="sma20" strokeWidth={2} dot={false}/><Line type="monotone" dataKey="sma50" strokeWidth={2} dot={false}/>
        </LineChart>
      </ResponsiveContainer>
    </section>

    <section className="panel">
      <h2>Daily Return Analysis</h2>
      <ResponsiveContainer width="100%" height={260}>
        <BarChart data={returnData}><CartesianGrid strokeDasharray="3 3"/><XAxis dataKey="date"/><YAxis/><Tooltip/><Bar dataKey="daily_return_pct"/></BarChart>
      </ResponsiveContainer>
    </section>
  </div>
}
function Metric({title,value}){ return <div className="metric"><span>{title}</span><strong>{value}</strong></div> }
createRoot(document.getElementById('root')).render(<App/>);
