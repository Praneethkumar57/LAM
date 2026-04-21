import React, { useState, useEffect, useCallback } from 'react';
import { BrowserRouter as Router, Routes, Route, Link, useNavigate } from 'react-router-dom';
import CreatePage from './CreatePage';
import JoinPage from './JoinPage';
import RoomSidebar from './RoomSidebar';

// The Home component is defined here inside App.jsx
function Home({ hasActiveServer, onStopServer }) {
  const navigate = useNavigate();
  
  return (
    <div style={{ textAlign: 'center', padding: '50px' }}>
      <h1 style={{ fontSize: '2.5rem', marginBottom: '10px' }}>Secure LAN Messenger</h1>
      <p style={{ color: '#888', marginBottom: '30px' }}>Communicate privately on your local network.</p>
      
      {/* Persisted Status Section */}
      <div style={{ 
        maxWidth: '500px', 
        margin: '0 auto 40px auto', 
        padding: '20px', 
        background: '#2c3e50', 
        borderRadius: '12px',
        border: hasActiveServer ? '2px solid #27ae60' : '2px dashed #555'
      }}>
        <h3>My Server Status</h3>
        {!hasActiveServer ? (
          <div>
            <p style={{ color: '#bdc3c7' }}>No active servers found.</p>
            <button 
              onClick={() => navigate('/create')} 
              style={{ padding: '10px 20px', cursor: 'pointer', background: '#27ae60', color: 'white', border: 'none', borderRadius: '5px' }}
            >
              + Create New Room
            </button>
          </div>
        ) : (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
            <p style={{ color: '#27ae60', fontWeight: 'bold' }}>● YOUR SERVER IS RUNNING</p>
            <p style={{ fontSize: '0.9rem', color: '#bdc3c7' }}>Server is active on the network. Stop it to host a new one.</p>
            <button 
              onClick={onStopServer} 
              style={{ padding: '12px', cursor: 'pointer', background: '#c0392b', color: 'white', border: 'none', borderRadius: '5px', fontWeight: 'bold' }}
            >
              STOP ACTIVE SERVER
            </button>
          </div>
        )}
      </div>

      <div style={{ display: 'flex', justifyContent: 'center', gap: '20px' }}>
        <button 
          onClick={() => navigate('/join')} 
          style={{ padding: '15px 30px', fontSize: '1.1rem', cursor: 'pointer', background: '#2980b9', color: 'white', border: 'none', borderRadius: '8px' }}
        >
          Join Manually
        </button>
      </div>
    </div>
  );
}

function App() {
  // Use localStorage so the app remembers the PID after navigation or refresh
  const [serverPid, setServerPid] = useState(() => localStorage.getItem('activeServerPid'));
  const [hasActiveServer, setHasActiveServer] = useState(false);

  const checkServerStatus = useCallback(async () => {
    const storedPid = localStorage.getItem('activeServerPid');
    if (!storedPid) {
      setHasActiveServer(false);
      return;
    }

    try {
      // Check if the specific process is still alive in the OS
      const res = await fetch('http://localhost:5000/server-status', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ pid: parseInt(storedPid) })
      });
      const data = await res.json();
      
      setHasActiveServer(data.active);
      if (!data.active) {
        localStorage.removeItem('activeServerPid');
        setServerPid(null);
      }
    } catch (err) {
      console.error("Status check failed:", err);
    }
  }, []);

  useEffect(() => {
    checkServerStatus();
    const interval = setInterval(checkServerStatus, 5000); // Poll every 5 seconds
    return () => clearInterval(interval);
  }, [checkServerStatus]);

  const handleStopServer = async () => {
    const pid = serverPid || localStorage.getItem('activeServerPid');
    if (!pid) return;

    try {
      await fetch('http://localhost:5000/stop-server', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ pid: parseInt(pid) })
      });
      setHasActiveServer(false);
      setServerPid(null);
      localStorage.removeItem('activeServerPid');
      alert("Server stopped successfully.");
    } catch (err) {
      console.error("Stop error:", err);
    }
  };

  const onServerCreated = (pid) => {
    setServerPid(pid);
    setHasActiveServer(true);
    localStorage.setItem('activeServerPid', pid);
  };

  return (
    <Router>
      <div style={{ display: 'flex', flexDirection: 'column', height: '100vh', width: '100vw', backgroundColor: '#1a1a1a', color: 'white' }}>
        <nav style={{ height: '60px', background: '#2c3e50', display: 'flex', alignItems: 'center', padding: '0 25px', gap: '25px', borderBottom: '1px solid #444', flexShrink: 0 }}>
          <Link to="/" style={{ color: '#fff', textDecoration: 'none', fontWeight: 'bold', fontSize: '1.2rem' }}>Messenger Hub</Link>
          <Link to="/create" style={{ color: '#bdc3c7', textDecoration: 'none' }}>Create</Link>
          <Link to="/join" style={{ color: '#bdc3c7', textDecoration: 'none' }}>Join</Link>
          {hasActiveServer && <span style={{ marginLeft: 'auto', color: '#27ae60', fontSize: '0.8rem' }}>● Server Active</span>}
        </nav>

        <div style={{ display: 'flex', flex: 1, overflow: 'hidden' }}>
          <main style={{ flex: 1, padding: '40px', overflowY: 'auto' }}>
            <Routes>
              <Route path="/" element={<Home hasActiveServer={hasActiveServer} onStopServer={handleStopServer} />} />
              <Route path="/create" element={<CreatePage onServerCreated={onServerCreated} hasActiveServer={hasActiveServer} onStopServer={handleStopServer} />} />
              <Route path="/join" element={<JoinPage />} />
            </Routes>
          </main>
          <div style={{ width: '300px', flexShrink: 0 }}>
            <RoomSidebar />
          </div>
        </div>
      </div>
    </Router>
  );
}

export default App;
