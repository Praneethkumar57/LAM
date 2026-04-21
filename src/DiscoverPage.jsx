import React from 'react';

function DiscoverPage() {
  const startDiscovery = async () => {
    await fetch('http://localhost:5000/discover');
  };

  return (
    <div style={{ padding: '20px', textAlign: 'center' }}>
      <h2>Room Discovery</h2>
      <p>Click below to scan your local area network for active rooms.</p>
      <button onClick={startDiscovery} style={{ padding: '10px 20px', background: '#646cff', color: 'white' }}>
        Open Scanner
      </button>
    </div>
  );
}

export default DiscoverPage;
