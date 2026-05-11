import React, { useState, useEffect } from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { Activity, Play, CheckCircle } from 'lucide-react';
import axios from 'axios';

export default function Dashboard({ datasetPath }) {
  const [runId, setRunId] = useState(null);
  const [status, setStatus] = useState('idle'); // idle, running, completed
  const [generations, setGenerations] = useState([]);
  const [isStarting, setIsStarting] = useState(false);

  const startEvolution = async () => {
    setIsStarting(true);
    try {
      const res = await axios.post('http://localhost:5000/api/evolve/start', {
        dataset_path: datasetPath,
        generations: 5,
        pop_size: 6
      });
      setRunId(res.data.run_id);
      setStatus('running');
    } catch (err) {
      console.error(err);
      alert("Failed to start evolution");
    } finally {
      setIsStarting(false);
    }
  };

  useEffect(() => {
    let interval;
    if (status === 'running' && runId) {
      interval = setInterval(async () => {
        try {
          const res = await axios.get(`http://localhost:5000/api/evolve/progress?run_id=${runId}`);
          if (res.data) {
            setGenerations(res.data.generations);
            if (res.data.status === 'completed') {
              setStatus('completed');
              clearInterval(interval);
            }
          }
        } catch (err) {
          console.error(err);
        }
      }, 2000);
    }
    return () => clearInterval(interval);
  }, [status, runId]);

  return (
    <div className="glass-panel">
      <h2><Activity /> Evolution Dashboard</h2>
      
      {status === 'idle' && (
        <div style={{textAlign: 'center', padding: '40px 0'}}>
          <p className="subtitle" style={{marginBottom: '20px'}}>Dataset ready. Start the Genetic Algorithm to find the best architecture.</p>
          <button className="btn-primary" onClick={startEvolution} disabled={isStarting}>
            {isStarting ? <div className="loader"></div> : <Play size={18} />} 
            Start Evolution
          </button>
        </div>
      )}

      {status !== 'idle' && (
        <div className="dashboard-grid">
          <div className="main-content">
            <div className="chart-container">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart
                  data={generations}
                  margin={{ top: 5, right: 30, left: 20, bottom: 5 }}
                >
                  <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.1)" />
                  <XAxis dataKey="gen_number" stroke="#94a3b8" label={{ value: 'Generation', position: 'insideBottomRight', offset: 0, fill: '#94a3b8' }} />
                  <YAxis stroke="#94a3b8" domain={[0, 100]} label={{ value: 'Accuracy (%)', angle: -90, position: 'insideLeft', fill: '#94a3b8' }} />
                  <Tooltip 
                    contentStyle={{ backgroundColor: '#1e293b', border: '1px solid rgba(255,255,255,0.1)', borderRadius: '8px' }}
                    itemStyle={{ color: '#fff' }}
                  />
                  <Legend />
                  <Line type="monotone" dataKey="best_fitness" name="Best Accuracy" stroke="#10b981" strokeWidth={3} dot={{ r: 4 }} activeDot={{ r: 6 }} />
                  <Line type="monotone" dataKey="avg_fitness" name="Avg Accuracy" stroke="#3b82f6" strokeWidth={2} dot={{ r: 3 }} />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>
          
          <div className="sidebar">
            <div className="stat-box">
              <span>Status</span>
              <span style={{display: 'flex', alignItems: 'center', gap: '8px'}}>
                {status === 'running' ? <><div className="loader"></div> Evolving</> : <><CheckCircle size={18} color="#10b981" /> Completed</>}
              </span>
            </div>
            
            <div className="stat-box">
              <span>Current Generation</span>
              <span className="stat-value">{generations.length > 0 ? generations[generations.length - 1].gen_number : 0}</span>
            </div>
            
            <div className="stat-box">
              <span>Best Accuracy</span>
              <span className="stat-value">
                {generations.length > 0 ? `${generations[generations.length - 1].best_fitness.toFixed(2)}%` : '-'}
              </span>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
