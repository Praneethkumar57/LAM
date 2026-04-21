import React, { useState, useEffect } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';

function JoinPage() {
  const navigate = useNavigate();
  const location = useLocation();
  // Ensure we start with empty strings, not null
  const [formData, setFormData] = useState({ ip: '', nickname: '' });

  useEffect(() => {
    const params = new URLSearchParams(location.search);
    const urlIp = params.get('ip');
    // Only update if we actually found an IP in the URL
    if (urlIp) {
      setFormData(prev => ({ ...prev, ip: urlIp }));
    }
  }, [location]);

  const handleJoin = async () => {
    try {
      const response = await fetch('http://localhost:5000/join-room', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(formData)
      });
      if (response.ok) {
        alert("Joining room...");
      }
    } catch (err) {
      console.error("Failed to connect to bridge:", err);
    }
  };

  return (
    <div style={{ maxWidth: '400px', color: 'white' }}>
      <button 
        onClick={() => navigate('/')} 
        style={{ marginBottom: '20px', background: 'none', border: 'none', color: '#3498db', cursor: 'pointer', fontSize: '16px' }}
      >
        ← Back to Dashboard
      </button>
      
      <h2 style={{ marginBottom: '20px' }}>Join a Room</h2>
      <div style={{ display: 'flex', flexDirection: 'column', gap: '15px' }}>
        <input 
          type="text" 
          placeholder="Server IP" 
          value={formData.ip || ''} // Fallback to empty string if null
          style={{ padding: '10px', borderRadius: '4px', border: '1px solid #444', background: '#222', color: 'white' }}
          onChange={e => setFormData({...formData, ip: e.target.value})} 
        />
        <input 
          type="text" 
          placeholder="Your Nickname" 
          style={{ padding: '10px', borderRadius: '4px', border: '1px solid #444', background: '#222', color: 'white' }}
          onChange={e => setFormData({...formData, nickname: e.target.value})} 
        />
        <button 
          onClick={handleJoin} 
          style={{ padding: '12px', background: '#3498db', color: 'white', border: 'none', borderRadius: '4px', cursor: 'pointer', fontWeight: 'bold' }}
        >
          Open Chat Terminal
        </button>
      </div>
    </div>
  );
}

export default JoinPage; // <--- THIS IS THE MOST IMPORTANT LINE
