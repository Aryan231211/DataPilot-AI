
function Datasets({
  dataset,
  datasets,
  activeDatasetId,
  onSelectDataset,
}) {
  if (datasets.length === 0) {
    return (
      <div className="empty-state">
        <h3>No datasets uploaded</h3>
        <p>Upload a CSV or Excel file to manage your datasets.</p>
      </div>
    )
  }

  const profile = dataset?.profile

  return (
    <div className="datasets-page">
      <div className="welcome-section">
        <h2>Dataset Management</h2>
        <p>Manage and switch between your uploaded datasets.</p>
      </div>

      <div className="dataset-summary">
        <h3>Uploaded Datasets ({datasets.length})</h3>
        <p>Select a dataset to make it active across your workspace.</p>
      </div>

      <div className="dataset-table-card">
        <div className="table-wrapper">
          <table className="dataset-table">
            <thead>
              <tr>
                <th>Filename</th>
                <th>Rows</th>
                <th>Columns</th>
                <th>Quality Score</th>
                <th>Status</th>
                <th>Action</th>
              </tr>
            </thead>

            <tbody>
              {datasets.map((item) => {
                const isActive = item.dataset_id === activeDatasetId

                return (
                  <tr key={item.dataset_id}>
                    <td>{item.filename}</td>
                    <td>{item.profile?.rows ?? 0}</td>
                    <td>{item.profile?.columns ?? 0}</td>
                    <td>
                      {item.quality_report?.quality_score ?? '—'}
                    </td>
                    <td>{isActive ? 'Active' : 'Uploaded'}</td>
                    <td>
                      <button
                        className="preview-button"
                        onClick={() => onSelectDataset(item.dataset_id)}
                        disabled={isActive}
                      >
                        {isActive ? 'Selected' : 'Select'}
                      </button>
                    </td>
                  </tr>
                )
              })}
            </tbody>
          </table>
        </div>
      </div>

      {dataset && (
        <>
          <div className="dataset-summary">
            <h3>Selected Dataset: {dataset.filename}</h3>
            <p>Column information for your active dataset.</p>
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
              <div className="metric-value">
                {profile?.duplicate_rows ?? 0}
              </div>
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
        </>
      )}
    </div>
  )
}

export default Datasets
