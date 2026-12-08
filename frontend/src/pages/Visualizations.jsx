
import HistogramChart from '../components/visualizations/HistogramChart'
import CategoricalChart from '../components/visualizations/CategoricalChart'
import CorrelationChart from '../components/visualizations/CorrelationChart'
import MissingValuesChart from '../components/visualizations/MissingValuesChart'

function Visualizations({ dataset }) {
  if (!dataset) {
    return (
      <div className="empty-state">
        <h3>No dataset available</h3>
        <p>Upload a dataset to view its visualizations.</p>
      </div>
    )
  }

  const eda = dataset.eda_report
  const profile = dataset.profile

  return (
    <div className="visualizations-page">
      <div className="welcome-section">
        <h2>Data Visualizations</h2>
        <p>Explore distributions, categories, correlations and missing values.</p>
      </div>

      <div className="charts-grid">
        {Object.entries(eda?.distribution_analysis ?? {}).map(
          ([column, analysis]) => (
            <HistogramChart
              key={column}
              column={column}
              histogram={analysis.histogram ?? []}
            />
          )
        )}

        {Object.entries(eda?.categorical_analysis ?? {}).map(
          ([column, analysis]) => (
            <CategoricalChart
              key={column}
              column={column}
              topValues={analysis.top_values ?? []}
            />
          )
        )}

        {Object.keys(eda?.correlation_analysis ?? {}).length > 0 && (
          <CorrelationChart
            correlations={eda.correlation_analysis}
          />
        )}

        {profile?.missing_values && (
          <MissingValuesChart
            missingValues={profile.missing_values}
          />
        )}
      </div>
    </div>
  )
}

export default Visualizations
