
import axios from 'axios'

const api = axios.create({
  baseURL: 'http://127.0.0.1:8000',
})

export const uploadDataset = async (file) => {
  const formData = new FormData()
  formData.append('file', file)

  const response = await api.post(
    '/api/v1/datasets/upload',
    formData
  )

  return response.data
}
export const uploadMultipleDatasets = async (files) => {
  const formData = new FormData()

  files.forEach((file) => {
    formData.append('files', file)
  })

  const response = await api.post(
    '/api/v1/datasets/upload/multiple',
    formData
  )

  return response.data
}
export const getDatasets = async () => {
  const response = await api.get('/api/v1/datasets')
  return response.data
}
export const getDatasetReport = async (datasetId) => {
  const response = await api.get(
    `/api/v1/datasets/${datasetId}/report`
  )

  return response.data
}

export const downloadDatasetReport = async (datasetId) => {
  const response = await api.get(
    `/api/v1/datasets/${datasetId}/report/pdf`,
    {
      responseType: 'blob',
    }
  )

  return response.data
}

export const checkBackendHealth = async () => {
  const response = await api.get('/health')
  return response.data
}

export const previewDatasetCleaning = async (datasetId, operations) => {
  const response = await api.post(
    `/api/v1/datasets/${datasetId}/clean`,
    { operations }
  )
  return response.data
}

export const exportCleanedDataset = async (datasetId, operations, fileFormat) => {
  const response = await api.post(
    `/api/v1/datasets/${datasetId}/export`,
    { operations },
    {
      params: { file_format: fileFormat },
      responseType: 'blob',
    }
  )
  return response.data
}


export default api
