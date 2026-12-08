
function Datasets({ dataset }) {
  if (!dataset) {
    return (
      <div className="empty-state">
        <h3>No datasets uploaded</h3>
        <p>Upload a CSV or Excel file to manage your datasets.</p>
      </div>
    )
  }

  const profile = dataset.profile

  return (
    <div className="datasets-page">
      <div className="welcome-section">
        <h2>Dataset Management</h2>
        <p>View your uploaded dataset and its structure.</p>
      </div>

      <div className="dataset-summary">
        <h3>{dataset.filename}</h3>
        <p>Successfully uploaded and analysed.</p>
      </div>

      <div className="metrics-grid">
        <div className="metric-card">
          <span className="metric-title">Total Rows</span>
          <div className="metric-value">{profile?.rows ?? 0}</div>
          <span className="metric-subtitle">Dataset records</span>
        </div>

        <div className="metric-card">
          <span className="metric-title">Total Columns</span>
          <div className="metric-value">{profile?.columns ?? 0}</div>
          <span className="metric-subtitle">Dataset features</span>
        </div>

        <div className="metric-card">
          <span className="metric-title">Duplicate Rows</span>
          <div className="metric-value">{profile?.duplicate_rows ?? 0}</div>
          <span className="metric-subtitle">Duplicate records</span>
        </div>
      </div>

      <div className="dataset-table-card">
        <h3>Column Information</h3>

        <div className="table-wrapper">
          <table className="dataset-table">
            <thead>
              <tr>
                <th>Column Name</th>
                <th>Data Type</th>
                <th>Missing Values</th>
              </tr>
            </thead>

            <tbody>
              {Object.entries(profile?.data_types ?? {}).map(
                ([column, dataType]) => (
                  <tr key={column}>
                    <td>{column}</td>
                    <td>{dataType}</td>
                    <td>
                      {profile?.missing_values?.[column] ?? 0}
                    </td>
                  </tr>
                )
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}

export default Datasets
