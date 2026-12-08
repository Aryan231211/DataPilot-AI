
import MetricCard from '../components/MetricCard'

function Overview({ dataset }) {
  if (!dataset) {
    return (
      <div className="overview-page">
        <div className="welcome-section">
          <h2>Welcome to DataPilot AI</h2>
          <p>
            Your intelligent workspace for automated data analysis.
          </p>
        </div>

        <div className="empty-state">
          <h3>No dataset uploaded yet</h3>
          <p>
            Upload a CSV or Excel file to start analysing your data.
          </p>
        </div>
      </div>
    )
  }

  const profile = dataset.profile
  const quality = dataset.quality_report
  const eda = dataset.eda_report

  const qualityScore = quality?.quality_score

  const metrics = [
    {
      title: 'Total Rows',
      value: profile?.rows ?? 0,
      subtitle: 'Records in dataset',
      icon: '▤',
    },
    {
      title: 'Total Columns',
      value: profile?.columns ?? 0,
      subtitle: 'Dataset features',
      icon: '▥',
    },
    {
      title: 'Quality Score',
      value:
        typeof qualityScore === 'number'
          ? `${qualityScore.toFixed(1)} / 100`
          : 'N/A',
      subtitle: quality?.quality_status ?? 'Not available',
      icon: '◈',
    },
    {
      title: 'Total Insights',
      value: eda?.insight_count ?? 0,
      subtitle: 'Analysis findings',
      icon: '✧',
    },
    {
      title: 'Missing Values',
      value: quality?.missing_cells ?? 0,
      subtitle: 'Missing cells detected',
      icon: '!',
    },
    {
      title: 'Duplicate Rows',
      value: quality?.duplicate_rows ?? 0,
      subtitle: 'Duplicate records detected',
      icon: '⧉',
    },
  ]

  return (
    <div className="overview-page">
      <div className="welcome-section">
        <h2>Welcome to DataPilot AI</h2>
        <p>
          Your dataset analysis overview and key performance indicators.
        </p>
      </div>

      <div className="dataset-summary">
        <h3>{dataset.filename}</h3>
        <p>Your dataset has been uploaded and analysed successfully.</p>
      </div>

      <div className="metrics-grid">
        {metrics.map((metric) => (
          <MetricCard
            key={metric.title}
            title={metric.title}
            value={metric.value}
            subtitle={metric.subtitle}
            icon={metric.icon}
          />
        ))}
      </div>
    </div>
  )
}

export default Overview
