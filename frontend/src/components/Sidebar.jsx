
function Sidebar({ activePage, onNavigate, backendOnline }) {
  const menuItems = [
    { id: 'overview', label: 'Overview', icon: '▦' },
    { id: 'datasets', label: 'Datasets', icon: '▤' },
    { id: 'quality', label: 'Data Quality', icon: '◈' },
    { id: 'visualizations', label: 'Visualizations', icon: '▥' },
    { id: 'reports', label: 'Reports', icon: '▧' },
    { id: 'cleaning', label: 'Data Cleaning', icon: '✦' },
  ]

  return (
    <aside className="sidebar">
      <div className="brand">
        <div className="brand-icon">D</div>
        <div>
          <h2>DataPilot AI</h2>
          <span>DATA INTELLIGENCE</span>
        </div>
      </div>

      <div className="sidebar-section">WORKSPACE</div>

      <nav className="sidebar-nav">
        {menuItems.map((item) => (
          <button
            key={item.id}
            className={`nav-item ${
              activePage === item.id ? 'active' : ''
            }`}
            onClick={() => onNavigate(item.id)}
          >
            <span className="nav-icon">{item.icon}</span>
            <span>{item.label}</span>
          </button>
        ))}
      </nav>

      <div className="sidebar-bottom">
        <div className="connection-card">
          <span
            className={`status-dot ${
              backendOnline ? 'online' : 'offline'
            }`}
          />
          <div>
            <strong>Backend API</strong>
            <p>{backendOnline ? 'Connected' : 'Disconnected'}</p>
          </div>
        </div>

        <div className="sidebar-version">
          DataPilot AI · v0.1.0
        </div>
      </div>
    </aside>
  )
}

export default Sidebar
