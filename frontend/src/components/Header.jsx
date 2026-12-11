
function Header({ title, description, onUpload, uploading }) {
  return (
    <header className="dashboard-header">
      <div>
        <h1>{title}</h1>
        <p>{description}</p>
      </div>

      <div className="header-actions">
        <label className="upload-button">
          {uploading ? 'Uploading...' : '+ Upload Dataset'}
          <input
            type="file"
            accept=".csv,.xlsx,.xls"
            multiple
            onChange={onUpload}
            disabled={uploading}
            hidden
          />
        </label>

        <div className="user-avatar">DP</div>
      </div>
    </header>
  )
}

export default Header
