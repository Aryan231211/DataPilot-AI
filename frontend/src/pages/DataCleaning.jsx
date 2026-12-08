
import { useState } from 'react'
import {
  previewDatasetCleaning,
  exportCleanedDataset,
} from '../services/api'

function DataCleaning({ dataset }) {
  const [selectedOperations, setSelectedOperations] = useState([])
  const [preview, setPreview] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  if (!dataset) {
    return (
      <section className="cleaning-page">
        <div className="empty-state">
          <h2>No dataset available</h2>
          <p>Upload a dataset to view cleaning recommendations.</p>
        </div>
      </section>
    )
  }

  const recommendations =
    dataset.cleaning_report?.recommendations || []

  const toggleOperation = (recommendation) => {
    setError('')
    setPreview(null)

    const operation = {
      operation: recommendation.operation,
      column: recommendation.column,
      method: recommendation.suggested_method,
    }

    setSelectedOperations((current) => {
      const exists = current.some(
        (item) =>
          item.operation === operation.operation &&
          item.column === operation.column
      )

      return exists
        ? current.filter(
            (item) =>
              !(
                item.operation === operation.operation &&
                item.column === operation.column
              )
          )
        : [...current, operation]
    })
  }

  const handlePreview = async () => {
    if (selectedOperations.length === 0) {
      setError('Please select at least one cleaning operation.')
      return
    }

    setLoading(true)
    setError('')
    setPreview(null)

    try {
      const result = await previewDatasetCleaning(
        dataset.dataset_id,
        selectedOperations
      )
      setPreview(result)
    } catch (err) {
      const detail = err.response?.data?.detail
      setError(
        typeof detail === 'string'
          ? detail
          : 'Unable to generate cleaning preview. Please try again.'
      )
    } finally {
      setLoading(false)
    }
  }

  const handleExport = async (fileFormat) => {
    if (selectedOperations.length === 0) {
      setError('Please select at least one cleaning operation.')
      return
    }

    setLoading(true)
    setError('')

    try {
      const blob = await exportCleanedDataset(
        dataset.dataset_id,
        selectedOperations,
        fileFormat
      )

      const url = window.URL.createObjectURL(blob)
      const link = document.createElement('a')

      link.href = url
      link.download = `${dataset.filename.replace(/\.[^/.]+$/, '')}_cleaned.${fileFormat}`

      document.body.appendChild(link)
      link.click()
      link.remove()
      window.URL.revokeObjectURL(url)
    } catch {
      setError(
        `Unable to export the cleaned ${fileFormat.toUpperCase()} file.`
      )
    } finally {
      setLoading(false)
    }
  }

  return (
    <section className="cleaning-page">
      <div className="cleaning-header">
        <div>
          <h2>Cleaning Recommendations</h2>
          <p>
            Review suggested changes before applying them to your dataset.
          </p>
        </div>

        <span className="recommendation-count">
          {recommendations.length} recommendations
        </span>
      </div>

      <div className="recommendations-list">
        {recommendations.length === 0 ? (
          <div className="empty-state">
            <h3>Your dataset looks clean</h3>
            <p>No cleaning recommendations were found.</p>
          </div>
        ) : (
          recommendations.map((item, index) => (
            <div
              className="recommendation-card"
              key={`${item.operation}-${item.column || 'all'}-${index}`}
            >
              <div className="recommendation-card-header">
                <h3>
                  {item.operation === 'handle_missing_values'
                    ? 'Handle Missing Values'
                    : item.operation === 'remove_duplicates'
                      ? 'Remove Duplicate Rows'
                      : item.operation === 'trim_whitespace'
                        ? 'Trim Whitespace'
                        : 'Review Constant Column'}
                </h3>

                <span className="approval-label">
                  Requires approval
                </span>
              </div>

              <p>{item.description}</p>

              <div className="recommendation-details">
                <span>
                  <strong>Column:</strong> {item.column || 'All columns'}
                </span>
                <span>
                  <strong>Affected rows:</strong> {item.affected_rows}
                </span>
                <span>
                  <strong>Suggested method:</strong> {item.suggested_method}
                </span>
              </div>

              {item.operation !== 'review_constant_column' && (
                <label className="cleaning-checkbox">
                  <input
                    type="checkbox"
                    checked={selectedOperations.some(
                      (operation) =>
                        operation.operation === item.operation &&
                        operation.column === item.column
                    )}
                    onChange={() => toggleOperation(item)}
                    disabled={loading}
                  />
                  Select this operation
                </label>
              )}
            </div>
          ))
        )}
      </div>

      <div className="cleaning-actions">
        <p>
          Selected operations: <strong>{selectedOperations.length}</strong>
        </p>

        <button
          className="preview-button"
          onClick={handlePreview}
          disabled={loading || selectedOperations.length === 0}
        >
          {loading ? 'Processing...' : 'Preview Changes'}
        </button>

        <button
          className="export-button"
          onClick={() => handleExport('csv')}
          disabled={loading || selectedOperations.length === 0}
        >
          Export CSV
        </button>

        <button
          className="export-button"
          onClick={() => handleExport('xlsx')}
          disabled={loading || selectedOperations.length === 0}
        >
          Export Excel
        </button>
      </div>

      {error && <div className="error-message">{error}</div>}

      {preview && (
        <div className="cleaning-preview">
          <h2>Cleaning Preview</h2>

          <div className="preview-summary">
            <span>
              Original rows: <strong>{preview.original_rows}</strong>
            </span>
            <span>
              Cleaned rows: <strong>{preview.cleaned_rows}</strong>
            </span>
            <span>
              Operations applied:{' '}
              <strong>{preview.applied_operations?.length || 0}</strong>
            </span>
          </div>

          <p className="preview-note">
            Showing up to {preview.preview_rows} rows. Your original dataset
            has not been modified.
          </p>

          {preview.preview?.length > 0 && (
            <div className="table-wrapper">
              <table className="dataset-table">
                <thead>
                  <tr>
                    {Object.keys(preview.preview[0]).map((column) => (
                      <th key={column}>{column}</th>
                    ))}
                  </tr>
                </thead>

                <tbody>
                  {preview.preview.map((row, index) => (
                    <tr key={index}>
                      {Object.keys(preview.preview[0]).map((column) => (
                        <td key={column}>
                          {row[column] == null ? '—' : String(row[column])}
                        </td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      )}
    </section>
  )
}

export default DataCleaning
