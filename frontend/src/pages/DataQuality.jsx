function DataQuality({ dataset }) {
  if (!dataset) {
    return (
      <div className="empty-state">
        <h3>No dataset available</h3>
        <p>Upload a dataset to view its quality analysis.</p>
      </div>
    )
  }

  const quality = dataset.quality_report
  const breakdown = quality?.score_breakdown ?? {}

  return (
    <div className="quality-page">
      <div className="welcome-section">
        <h2>Data Quality Analysis</h2>
        <p>Understand the reliability and completeness of your data.</p>
      </div>

      <div className="quality-score-card">
        <div>
          <h3>Overall Quality Score</h3>
          <p>Based on five data quality indicators</p>
        </div>

        <div className="quality-score">
          <strong>{quality?.quality_score ?? 0}</strong>
          <span>/ 100</span>
          <div>{quality?.quality_status ?? 'Unknown'}</div>
        </div>
      </div>

      <div className="metrics-grid">
        <div className="metric-card">
          <span className="metric-title">Missing Cells</span>
          <div className="metric-value">
            {quality?.missing_cells ?? 0}
          </div>
        </div>

        <div className="metric-card">
          <span className="metric-title">Missing Percentage</span>
          <div className="metric-value">
            {quality?.missing_percentage ?? 0}%
          </div>
        </div>

        <div className="metric-card">
          <span className="metric-title">Duplicate Rows</span>
          <div className="metric-value">
            {quality?.duplicate_rows ?? 0}
          </div>
        </div>

        <div className="metric-card">
          <span className="metric-title">Warnings</span>
          <div className="metric-value">
            {quality?.warning_count ?? 0}
          </div>
        </div>
      </div>

      <div className="quality-details-card">
        <h3>Quality Score Breakdown</h3>

        {Object.entries(breakdown).map(([name, penalty]) => (
          <div className="penalty-row" key={name}>
            <span>
              {name.replaceAll('_', ' ').replace('penalty', '').trim()}
            </span>
            <strong>{penalty.toFixed(2)} points</strong>
          </div>
        ))}
      </div>

      <div className="quality-details-card">
        <h3>Quality Warnings</h3>

        {quality?.warnings?.length > 0 ? (
          quality.warnings.map((warning, index) => (
            <div className="warning-item" key={`${warning.code}-${index}`}>
              <strong>{warning.severity.toUpperCase()}</strong>
              <p>{warning.message}</p>
            </div>
          ))
        ) : (
          <p>No quality warnings detected.</p>
        )}
      </div>
    </div>
  )
}

export default DataQuality