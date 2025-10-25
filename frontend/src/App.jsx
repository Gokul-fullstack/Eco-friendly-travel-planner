import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { LineChart, Line, XAxis, YAxis, Tooltip, CartesianGrid } from 'recharts';

export default function App(){
  const [form, setForm] = useState({
    source: '', destination: '', distance: 100, transport:'train',
    hotel:'eco', activity:'nature', user_pref:0.7
  });
  const [result, setResult] = useState(null);
  const [history, setHistory] = useState([]);

  useEffect(()=>{
    const h = localStorage.getItem('eco_history');
    if(h) setHistory(JSON.parse(h));
  }, []);

  useEffect(()=>{ localStorage.setItem('eco_history', JSON.stringify(history)); }, [history]);

  const handleChange = e => {
    const { name, value } = e.target;
    setForm(prev => ({...prev, [name]: name==='distance' || name==='user_pref' ? Number(value) : value}));
  };

  const submit = async e => {
    e.preventDefault();
    try{
      const resp = await axios.post('http://127.0.0.1:5000/api/plan', {
        distance: form.distance,
        transport: form.transport,
        hotel: form.hotel,
        activity: form.activity,
        user_pref: form.user_pref
      });
      setResult(resp.data);
      const entry = {
        id: Date.now(),
        src: form.source, dst: form.destination,
        eco_score: resp.data.eco_score,
        emission: resp.data.estimated_emission_kg,
        badge: resp.data.badge
      };
      setHistory(prev => [entry, ...prev].slice(0,20));
    }catch(err){
      alert('Error contacting backend: '+err);
    }
  };

  return (
    <div className="app">
      <header><h1>🌍 Eco-Friendly Travel Planner</h1></header>
      <main>
        <section className="form">
          <form onSubmit={submit}>
            <input name="source" placeholder="Source" value={form.source} onChange={handleChange} required />
            <input name="destination" placeholder="Destination" value={form.destination} onChange={handleChange} required />
            <label>Distance (km)</label>
            <input type="number" name="distance" value={form.distance} onChange={handleChange} />
            <label>Transport</label>
            <select name="transport" value={form.transport} onChange={handleChange}>
              <option value="train">Train</option>
              <option value="car">Car</option>
              <option value="bus">Bus</option>
              <option value="flight">Flight</option>
              <option value="bike">Bike</option>
            </select>
            <label>Hotel</label>
            <select name="hotel" value={form.hotel} onChange={handleChange}>
              <option value="eco">Eco Stay</option>
              <option value="budget">Budget</option>
              <option value="luxury">Luxury</option>
            </select>
            <label>Activity</label>
            <select name="activity" value={form.activity} onChange={handleChange}>
              <option value="nature">Nature</option>
              <option value="culture">Culture</option>
              <option value="adventure">Adventure</option>
            </select>
            <label>User eco preference (0-1)</label>
            <input type="range" name="user_pref" min="0" max="1" step="0.05" value={form.user_pref} onChange={handleChange} />
            <div className="submit-row">
              <button type="submit">Plan Trip</button>
            </div>
          </form>
        </section>

        <section className="result">
          {result ? (
            <div className="card">
              <h2>Result</h2>
              <p><strong>Eco Score:</strong> {result.eco_score}</p>
              <p><strong>Est. Emission:</strong> {result.estimated_emission_kg} kg CO₂</p>
              <p><strong>Badge:</strong> {result.badge}</p>
              <p>{result.recommendation}</p>
            </div>
          ) : <div className="card">Plan a trip to see results</div>}
        </section>

        <section className="dashboard">
          <h2>Dashboard</h2>
          <div className="badges">
            {history.slice(0,6).map(h => (
              <div key={h.id} className="badge">
                <div className="badge-title">{h.badge}</div>
                <div>{h.src}→{h.dst}</div>
                <div>Score: {h.eco_score}</div>
                <div>Emission: {h.emission} kg</div>
              </div>
            ))}
          </div>
          <h3>Recent Scores</h3>
          <LineChart width={600} height={200} data={history.slice(0,10).map((d,i)=>({name: i+1, score:d.eco_score}))}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="name" />
            <YAxis domain={[0,100]} />
            <Tooltip />
            <Line type="monotone" dataKey="score" stroke="#82ca9d" />
          </LineChart>
        </section>
      </main>
      <footer>Prototype — ML-based recommendation (synthetic)</footer>
    </div>
  );
}