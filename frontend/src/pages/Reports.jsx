import { useEffect, useState } from 'react'
import {
  getDatasetReport,
  downloadDatasetReport,
} from '../services/api'

function Reports({ dataset }) {
  const [report, setReport] = useState(null)
  const [loading, setLoading] = useState(false)
  const [downloading, setDownloading] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    if (!dataset?.dataset_id) {
      setReport(null)
      return
    }

    const fetchReport = async () => {
      setLoading(true)
      setError('')
      setReport(null)

      try {
        const result = await getDatasetReport(dataset.dataset_id)
        setReport(result.report)
      } catch {
        setError('Unable to generate the analysis report.')
      } finally {
        setLoading(false)
      }
    }

    fetchReport()
  }, [dataset?.dataset_id])

  const handleDownload = async () => {
    setDownloading(true)
    setError('')

    try {
      const pdf = await downloadDatasetReport(dataset.dataset_id)
      const url = window.URL.createObjectURL(
        new Blob([pdf], { type: 'application/pdf' })
      )

      const link = document.createElement('a')
      link.href = url
      link.download = 'datapilot_analysis_report.pdf'
      document.body.appendChild(link)
      link.click()
      link.remove()

      window.URL.revokeObjectURL(url)
    } catch {
      setError('Unable to download the PDF report.')
    } finally {
      setDownloading(false)
    }
  }

  if (!dataset) {
    return (
      <div className="empty-state">
        <h3>No dataset available</h3>
        <p>Upload a dataset to generate an analysis report.</p>
      </div>
    )
  }

  if (loading) {
    return <div className="empty-state">Generating your report...</div>
  }

  if (error && !report) {
    return <div className="error-message">{error}</div>
  }

  if (!report) return null

  const overview = report.dataset_overview
  const quality = report.data_quality

  return (
    <div className="reports-page">
      <div className="welcome-section">
        <h2>Analysis Reports</h2>
        <p>Automated insights and findings for {dataset.filename}.</p>
      </div>

      <div className="report-header">
        <div>
          <h3>{report.report_title}</h3>
          <p>Generated: {new Date(report.generated_at).toLocaleString()}</p>
        </div>

        <button
          className="download-report-button"
          onClick={handleDownload}
          disabled={downloading}
        >
          {downloading ? 'Downloading...' : 'Download PDF'}
        </button>
      </div>

      {error && <div className="error-message">{error}</div>}

      <div className="quality-details-card">
        <h3>Executive Summary</h3>
        <p>{report.executive_summary}</p>
      </div>

      <div className="metrics-grid">
        <div className="metric-card">
          <span className="metric-title">Total Rows</span>
          <div className="metric-value">{overview.rows}</div>
        </div>

        <div className="metric-card">
          <span className="metric-title">Total Columns</span>
          <div className="metric-value">{overview.columns}</div>
        </div>

        <div className="metric-card">
          <span className="metric-title">Quality Score</span>
          <div className="metric-value">{quality.quality_score}/100</div>
          <span className="metric-subtitle">{quality.status}</span>
        </div>

        <div className="metric-card">
          <span className="metric-title">Statistical Insights</span>
          <div className="metric-value">
            {report.statistical_insights.length}
          </div>
        </div>
      </div>

      <div className="quality-details-card">
        <h3>Recommendations</h3>
        {report.recommendations.map((item, index) => (
          <div className="report-list-item" key={index}>
            {item}
          </div>
        ))}
      </div>

      <div className="quality-details-card">
        <h3>Numerical Findings</h3>
        {report.numerical_findings.length > 0 ? (
          report.numerical_findings.map((item) => (
            <div className="report-list-item" key={item.column}>
              <strong>{item.column}</strong>
              <p>
                Mean: {item.mean} | Median: {item.median}
              </p>
              <p>
                Minimum: {item.minimum} | Maximum: {item.maximum}
              </p>
            </div>
          ))
        ) : (
          <p>No numerical findings available.</p>
        )}
      </div>

      <div className="quality-details-card">
        <h3>Categorical Findings</h3>
        {report.categorical_findings.length > 0 ? (
          report.categorical_findings.map((item) => (
            <div className="report-list-item" key={item.column}>
              <strong>{item.column}</strong>
              <p>Unique values: {item.unique_values}</p>
              {item.top_values.map((value, index) => (
                <p key={index}>
                  {value.value}: {value.count}
                </p>
              ))}
            </div>
          ))
        ) : (
          <p>No categorical findings available.</p>
        )}
      </div>

      <div className="quality-details-card">
        <h3>Statistical Insights</h3>
        {report.statistical_insights.length > 0 ? (
          report.statistical_insights.map((item, index) => (
            <div className="report-list-item" key={index}>
              {typeof item === 'string'
                ? item
                : JSON.stringify(item)}
            </div>
          ))
        ) : (
          <p>No statistical insights available.</p>
        )}
      </div>

      <div className="quality-details-card">
        <h3>Limitations</h3>
        {report.limitations.map((item, index) => (
          <div className="report-list-item" key={index}>
            {item}
          </div>
        ))}
      </div>
    </div>
  )
}

export default Reports