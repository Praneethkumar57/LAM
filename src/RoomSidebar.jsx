import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';

function RoomSidebar() {
  const [rooms, setRooms] = useState([]);
  const [isScanning, setIsScanning] = useState(false);
  const navigate = useNavigate();
  
  const handleJoin = async (roomIp, nickname) => {
  try {
    const response = await fetch('http://localhost:5000/join-room', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ ip: roomIp, nickname: nickname })
    });

    const result = await response.json();

    if (response.status === 403) {
      // Show the restriction message to the user
      alert(result.message); 
    } else {
      console.log("Room joined!");
    }
  } catch (err) {
    console.error("Join error:", err);
  }
};

  const handleManualDiscover = async () => {
    setIsScanning(true);
    try {
      // 1. Trigger the background scan in bridge.py
      await fetch('http://localhost:5000/discover');
      
      // 2. Wait for the 3-second scan to finish before updating the UI
      setTimeout(async () => {
        const res = await fetch('http://localhost:5000/get-rooms');
        const data = await res.json();
        setRooms(Array.isArray(data) ? data : []);
        setIsScanning(false);
      }, 3500); 
      
    } catch (err) {
      console.error("Discovery error:", err);
      setIsScanning(false);
    }
  };

  return (
    <div style={{ 
      display: 'flex', 
      flexDirection: 'column', 
      height: '100vh', 
      width: '280px', 
      backgroundColor: '#2c3e50',
      borderLeft: '1px solid #444',
      position: 'fixed',
      right: 0,
      top: 0
    }}>
      {/* Scrollable area for room cards */}
      <aside style={{ 
        flex: 1, 
        color: 'white', 
        padding: '20px', 
        overflowY: 'auto' 
      }}>
        <h3 style={{ borderBottom: '2px solid #3498db', paddingBottom: '10px', marginTop: 0 }}>
          Active Rooms
        </h3>
        
        <div style={{ marginTop: '15px' }}>
          {rooms.length === 0 ? (
            <p style={{ color: '#bdc3c7', fontStyle: 'italic' }}>
              {isScanning ? "Scanning network..." : "No rooms found. Click Discover."}
            </p>
          ) : (
            rooms.map((room, i) => (
              <div key={i} style={{ 
                background: '#34495e', 
                padding: '12px', 
                borderRadius: '8px', 
                marginBottom: '10px',
                boxShadow: '0 2px 4px rgba(0,0,0,0.2)' 
              }}>
                <div style={{ fontWeight: 'bold' }}>{room.title}</div>
                <div style={{ fontSize: '12px', color: '#3498db' }}>IP: {room.ip}</div>
                <button 
                  onClick={() => navigate(`/join?ip=${room.ip}`)} 
                  style={{ 
                    marginTop: '10px', 
                    width: '100%', 
                    cursor: 'pointer', 
                    background: '#27ae60', 
                    border: 'none', 
                    color: 'white', 
                    padding: '8px', 
                    borderRadius: '4px' 
                  }}
                >
                  Join Room
                </button>
              </div>
            ))
          )}
        </div>
      </aside>

      {/* DISCOVER BUTTON - Fixed at the bottom of the sidebar */}
      <button 
        onClick={handleManualDiscover} 
        disabled={isScanning} 
        style={{ 
          padding: '20px', 
          backgroundColor: isScanning ? '#7f8c8d' : '#e67e22', 
          color: 'white', 
          border: 'none', 
          fontWeight: 'bold', 
          cursor: isScanning ? 'not-allowed' : 'pointer',
          fontSize: '16px',
          width: '100%'
        }}
      >
        {isScanning ? "SCANNING..." : "🔍 DISCOVER ROOMS"}
      </button>
    </div>
  );
}

export default RoomSidebar;
