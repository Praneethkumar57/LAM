import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';

function CreatePage({ onServerCreated, hasActiveServer, onStopServer }) {
  const navigate = useNavigate();
  const [formData, setFormData] = useState({ title: '', duration: '10', ip: '' });

  const handleCreate = async () => {
    if (hasActiveServer) {
        alert("You already have a server running! Stop it first.");
        return;
    }

    const response = await fetch('http://localhost:5000/create-room', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(formData),
    });
    
    const data = await response.json();
    if (response.ok && data.pid) {
        onServerCreated(data.pid); // Notify App.jsx
        navigate('/'); 
    }
  };

  return (
    <div style={{ maxWidth: '400px', margin: 'auto', padding: '20px' }}>
      <h2>Host a New Room</h2>
      {hasActiveServer ? (
          <div style={{ padding: '20px', background: '#c0392b', borderRadius: '8px', textAlign: 'center' }}>
              <p>Your server is currently active.</p>
              <button onClick={onStopServer} style={{ padding: '10px', cursor: 'pointer' }}>STOP IT NOW</button>
          </div>
      ) : (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
            <input type="text" placeholder="Room Title" onChange={e => setFormData({...formData, title: e.target.value})} />
            <input type="number" placeholder="Duration" onChange={e => setFormData({...formData, duration: e.target.value})} />
            <button onClick={handleCreate} style={{ backgroundColor: '#28a745', color: 'white', padding: '10px' }}>
              Launch Server
            </button>
          </div>
      )}
    </div>
  );
}

export default CreatePage;
