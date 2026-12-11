import { useEffect, useState } from 'react'
import './App.css'

import Sidebar from './components/Sidebar'
import Header from './components/Header'
import Overview from './pages/Overview'
import Datasets from './pages/Datasets'
import DataQuality from './pages/DataQuality'
import Reports from './pages/Reports'
import Visualizations from './pages/Visualizations'
import DataCleaning from './pages/DataCleaning'

import {
  uploadDataset,
  uploadMultipleDatasets,
  getDatasets,
  checkBackendHealth,
} from './services/api'

function App() {
  const [activePage, setActivePage] = useState('overview')
  const [backendOnline, setBackendOnline] = useState(false)
  const [datasets, setDatasets] = useState([])
const [activeDatasetId, setActiveDatasetId] = useState(null)

const dataset =
  datasets.find((item) => item.dataset_id === activeDatasetId) || null
  const [uploading, setUploading] = useState(false)
  const [error, setError] = useState('')

    useEffect(() => {
    const initializeApp = async () => {
      try {
        await checkBackendHealth()
        setBackendOnline(true)

        const savedDatasets = await getDatasets()
        setDatasets(savedDatasets)

        const savedActiveId = localStorage.getItem(
          'datapilot_active_dataset'
        )

        const activeExists = savedDatasets.some(
          (item) => item.dataset_id === savedActiveId
        )

        if (activeExists) {
          setActiveDatasetId(savedActiveId)
        } else if (savedDatasets.length > 0) {
          setActiveDatasetId(savedDatasets[0].dataset_id)
        }
      } catch {
        setBackendOnline(false)
      }
    }

    initializeApp()
  }, [])

  useEffect(() => {
    if (activeDatasetId) {
      localStorage.setItem(
        'datapilot_active_dataset',
        activeDatasetId
      )
    }
  }, [activeDatasetId])

  const handleUpload = async (event) => {
  const files = Array.from(event.target.files || [])

  if (files.length === 0) return

  setUploading(true)
  setError('')

  try {
    if (files.length === 1) {
      const result = await uploadDataset(files[0])

      setDatasets((current) => [result, ...current])
      setActiveDatasetId(result.dataset_id)
      setActivePage('overview')
    } else {
      const result = await uploadMultipleDatasets(files)

      const successfulUploads = result.successful_uploads || []
      const failedUploads = result.failed_uploads || []

      if (successfulUploads.length > 0) {
        setDatasets((current) => [
          ...successfulUploads,
          ...current,
        ])

        setActiveDatasetId(successfulUploads[0].dataset_id)
        setActivePage('overview')
      }

      if (failedUploads.length > 0) {
        setError(
          failedUploads
            .map((item) => `${item.filename}: ${item.error}`)
            .join(' | ')
        )
      }
    }
  } catch (err) {
    const detail = err.response?.data?.detail

    const errorMessage = Array.isArray(detail)
      ? detail.map((item) => item.msg).join(', ')
      : typeof detail === 'string'
        ? detail
        : 'Unable to upload dataset. Please try again.'

    setError(errorMessage)
  } finally {
    setUploading(false)
    event.target.value = ''
  }
}

  const pageDetails = {
    overview: {
      title: 'Overview',
      description: 'Your data intelligence workspace',
    },
    datasets: {
      title: 'Datasets',
      description: 'Manage your uploaded datasets',
    },
    quality: {
      title: 'Data Quality',
      description: 'Monitor and understand data quality',
    },
    visualizations: {
      title: 'Visualizations',
      description: 'Explore your data visually',
    },
    reports: {
      title: 'Reports',
      description: 'Access automated analysis reports',
    },
    cleaning: {
  title: 'Data Cleaning',
  description: 'Review recommendations and clean your dataset safely',
    },
  }

  const currentPage = pageDetails[activePage]

  return (
    <div className="app-layout">
      <Sidebar
        activePage={activePage}
        onNavigate={setActivePage}
        backendOnline={backendOnline}
      />

      <main className="main-content">
        <Header
          title={currentPage.title}
          description={currentPage.description}
          onUpload={handleUpload}
          uploading={uploading}
        />

        {error && (
          <div className="error-message">
            {error}
          </div>
        )}

        {activePage === 'overview' && (
  <Overview dataset={dataset} />
)}

{activePage === 'datasets' && (
  <Datasets
  dataset={dataset}
  datasets={datasets}
  activeDatasetId={activeDatasetId}
  onSelectDataset={setActiveDatasetId}
/>
)}
{activePage === 'quality' && (
  <DataQuality dataset={dataset} />
)}
{activePage === 'reports' && (
  <Reports dataset={dataset} />
)}
{activePage === 'cleaning' && <DataCleaning dataset={dataset} />}
{activePage === 'visualizations' && (
  <Visualizations dataset={dataset} />
)}
      </main>
    </div>
  )
}
export default App