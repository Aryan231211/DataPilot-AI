function MetricCard({ title, value, subtitle, icon }) {
  return (
    <div className="metric-card">
      <div className="metric-card-top">
        <span className="metric-title">{title}</span>
        <span className="metric-icon">{icon}</span>
      </div>

      <h2 className="metric-value">{value}</h2>
      <p className="metric-subtitle">{subtitle}</p>
    </div>
  )
}

export default MetricCard