import { useState, useRef, useEffect } from 'react'
import { uploadTransactionsCsv, createBatchTransactions, getTransactions } from '../services/api'
import './Transactions.css'

const LIMIT = 25
const emptyRow = () => ({
  id: Date.now() + Math.random(),
  party_rk: '',
  transaction_rk: '',
  real_transaction_datetime: '',
  merchant_type_code: '',
  merchant: '',
  category: '',
})

function formatDate(dateStr) {
  try {
    return new Date(dateStr).toLocaleString('ru-RU', {
      day: '2-digit', month: '2-digit', year: 'numeric',
      hour: '2-digit', minute: '2-digit',
    })
  } catch {
    return dateStr
  }
}

function formatFileSize(bytes) {
  if (bytes < 1024) return `${bytes} B`
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`
  return `${(bytes / 1024 / 1024).toFixed(1)} MB`
}

const MONTHS = ['Янв','Фев','Мар','Апр','Май','Июн','Июл','Авг','Сен','Окт','Ноя','Дек']

function DateTimePicker({ value, onChange }) {
  const now = new Date()
  const parsed = value ? new Date(value) : null
  const d = parsed && !isNaN(parsed) ? parsed : null

  const [localDay,   setLocalDay]   = useState(d ? d.getDate()        : '')
  const [localMonth, setLocalMonth] = useState(d ? d.getMonth() + 1   : '')
  const [localYear,  setLocalYear]  = useState(d ? d.getFullYear()    : now.getFullYear())
  const [localHour,  setLocalHour]  = useState(d ? d.getHours()       : '')
  const [localMin,   setLocalMin]   = useState(d ? d.getMinutes()     : '')

  useEffect(() => {
    if (!value) {
      setLocalDay('')
      setLocalMonth('')
      setLocalYear(now.getFullYear())
      setLocalHour('')
      setLocalMin('')
    }
  }, [value])

  const tryEmit = (day, month, year, hour, min) => {
    const nd = Number(day), nm = Number(month) - 1, ny = Number(year)
    const nh = Number(hour), nmin = Number(min)
    if (day !== '' && month !== '' && year !== '' && hour !== '' && min !== '') {
      const dt = new Date(ny, nm, nd, nh, nmin)
      if (!isNaN(dt)) {
        const pad = n => String(n).padStart(2, '0')
        onChange(`${ny}-${pad(nm + 1)}-${pad(nd)}T${pad(nh)}:${pad(nmin)}`)
        return
      }
    }
  }

  const handleDay = (v) => {
    setLocalDay(v)
    tryEmit(v, localMonth, localYear, localHour, localMin)
  }
  const handleMonth = (v) => {
    setLocalMonth(v)
    tryEmit(localDay, v, localYear, localHour, localMin)
  }
  const handleYear = (v) => {
    setLocalYear(v)
    tryEmit(localDay, localMonth, v, localHour, localMin)
  }
  const handleHour = (v) => {
    setLocalHour(v)
    tryEmit(localDay, localMonth, localYear, v, localMin)
  }
  const handleMin = (v) => {
    setLocalMin(v)
    tryEmit(localDay, localMonth, localYear, localHour, v)
  }

  const yearOptions = []
  for (let y = now.getFullYear(); y >= now.getFullYear() - 5; y--) yearOptions.push(y)

  return (
    <div className="dtp-wrap">
      <div className="dtp-row">
        <select className="dtp-sel dtp-day" value={localDay} onChange={e => handleDay(e.target.value)}>
          <option value="">ДД</option>
          {Array.from({length:31},(_,i)=>i+1).map(v=><option key={v} value={v}>{String(v).padStart(2,'0')}</option>)}
        </select>
        <select className="dtp-sel dtp-month" value={localMonth} onChange={e => handleMonth(e.target.value)}>
          <option value="">Мес</option>
          {MONTHS.map((m,i)=><option key={i+1} value={i+1}>{m}</option>)}
        </select>
        <select className="dtp-sel dtp-year" value={localYear} onChange={e => handleYear(e.target.value)}>
          {yearOptions.map(y=><option key={y} value={y}>{y}</option>)}
        </select>
      </div>
      <div className="dtp-row">
        <select className="dtp-sel dtp-hour" value={localHour} onChange={e => handleHour(e.target.value)}>
          <option value="">ЧЧ</option>
          {Array.from({length:24},(_,i)=>i).map(v=><option key={v} value={v}>{String(v).padStart(2,'0')}</option>)}
        </select>
        <span className="dtp-colon">:</span>
        <select className="dtp-sel dtp-min" value={localMin} onChange={e => handleMin(e.target.value)}>
          <option value="">ММ</option>
          {Array.from({length:60},(_,i)=>i).map(v=><option key={v} value={v}>{String(v).padStart(2,'0')}</option>)}
        </select>
        {d && <span className="dtp-preview">{formatDate(value)}</span>}
      </div>
    </div>
  )
}
export default function Transactions() {
  const [mode, setMode] = useState('file')

  
  const [dragOver, setDragOver] = useState(false)
  const [selectedFile, setSelectedFile] = useState(null)
  const [uploading, setUploading] = useState(false)
  const [fileResult, setFileResult] = useState(null)
  const fileInputRef = useRef(null)

  
  const [rows, setRows] = useState([emptyRow()])
  const [submitting, setSubmitting] = useState(false)
  const [manualResult, setManualResult] = useState(null)

  
  const [transactions, setTransactions] = useState([])
  const [txLoading, setTxLoading] = useState(false)
  const [hasMore, setHasMore] = useState(true)
  const txOffsetRef = useRef(0)

  const loadTransactions = async (reset = false) => {
    setTxLoading(true)
    const offset = reset ? 0 : txOffsetRef.current
    const data = await getTransactions(LIMIT, offset)
    if (reset) {
      setTransactions(data)
      txOffsetRef.current = data.length
    } else {
      setTransactions(prev => [...prev, ...data])
      txOffsetRef.current += data.length
    }
    setHasMore(data.length === LIMIT)
    setTxLoading(false)
  }

  useEffect(() => { loadTransactions(true) }, [])

  
  const handleDragOver = (e) => { e.preventDefault(); setDragOver(true) }
  const handleDragLeave = (e) => { e.preventDefault(); setDragOver(false) }

  const applyFile = (file) => {
    if (!file) return
    const isCSV = file.name.toLowerCase().endsWith('.csv') ||
      file.type === 'text/csv' || file.type === 'application/csv'
    if (!isCSV) {
      setFileResult({ ok: false, error: 'Допустимый формат: CSV' })
      return
    }
    setSelectedFile(file)
    setFileResult(null)
  }

  const handleDrop = (e) => {
    e.preventDefault()
    setDragOver(false)
    applyFile(e.dataTransfer.files[0])
  }

  const handleFileInputChange = (e) => {
    applyFile(e.target.files[0])
    e.target.value = ''
  }

  const handleUploadCsv = async () => {
    if (!selectedFile || uploading) return
    setUploading(true)
    setFileResult(null)
    const result = await uploadTransactionsCsv(selectedFile)
    setFileResult(result)
    if (result.ok) {
      setSelectedFile(null)
      loadTransactions(true)
    }
    setUploading(false)
  }

  
  const addRow = () => setRows(prev => [...prev, emptyRow()])
  const removeRow = (id) => setRows(prev => prev.filter(r => r.id !== id))
  const updateRow = (id, field, value) =>
    setRows(prev => prev.map(r => r.id === id ? { ...r, [field]: value } : r))

  const handleManualSubmit = async () => {
    for (const row of rows) {
      if (!row.party_rk.trim() || !row.transaction_rk.trim() ||
          !row.real_transaction_datetime || !row.merchant_type_code.trim() ||
          !row.merchant.trim() || !row.category.trim()) {
        setManualResult({ ok: false, error: 'Заполните все поля во всех транзакциях' })
        return
      }
    }
    setSubmitting(true)
    setManualResult(null)
    const payload = rows.map(row => ({
      party_rk: row.party_rk.trim(),
      transaction_rk: row.transaction_rk.trim(),
      real_transaction_datetime: new Date(row.real_transaction_datetime).toISOString(),
      merchant_type_code: row.merchant_type_code.trim(),
      merchant: row.merchant.trim(),
      category: row.category.trim(),
    }))
    const result = await createBatchTransactions(payload)
    setManualResult(result)
    if (result.ok) {
      setRows([emptyRow()])
      loadTransactions(true)
    }
    setSubmitting(false)
  }

  const switchMode = (m) => {
    setMode(m)
    setFileResult(null)
    setManualResult(null)
  }

  return (
    <div className="tx-page">

      
      <div className="tx-card">
        <div className="tx-card-header">
          <div className="tx-card-icon">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              <rect x="1" y="4" width="22" height="16" rx="2" ry="2"/>
              <line x1="1" y1="10" x2="23" y2="10"/>
            </svg>
          </div>
          <h2 className="tx-card-title">Загрузка транзакций</h2>
        </div>

        
        <div className="tx-toggle">
          <button
            className={`tx-toggle-btn ${mode === 'file' ? 'active' : ''}`}
            onClick={() => switchMode('file')}
          >
            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/>
              <polyline points="17 8 12 3 7 8"/>
              <line x1="12" y1="3" x2="12" y2="15"/>
            </svg>
            CSV файл
          </button>
          <button
            className={`tx-toggle-btn ${mode === 'manual' ? 'active' : ''}`}
            onClick={() => switchMode('manual')}
          >
            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              <line x1="12" y1="5" x2="12" y2="19"/>
              <line x1="5" y1="12" x2="19" y2="12"/>
            </svg>
            Вручную
          </button>
        </div>

        
        {mode === 'file' && (
          <div className="tx-file-section">
            <div
              className={`tx-dropzone${dragOver ? ' drag-over' : ''}${selectedFile ? ' has-file' : ''}`}
              onDragOver={handleDragOver}
              onDragLeave={handleDragLeave}
              onDrop={handleDrop}
              onClick={() => !selectedFile && fileInputRef.current?.click()}
              role="button"
              tabIndex={0}
              onKeyDown={(e) => e.key === 'Enter' && !selectedFile && fileInputRef.current?.click()}
            >
              {!selectedFile ? (
                <>
                  <div className="tx-dz-icon">
                    <svg width="38" height="38" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
                      <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/>
                      <polyline points="17 8 12 3 7 8"/>
                      <line x1="12" y1="3" x2="12" y2="15"/>
                    </svg>
                  </div>
                  <p className="tx-dz-text">Перетащите CSV файл сюда</p>
                  <p className="tx-dz-hint">или нажмите для выбора</p>
                </>
              ) : (
                <div className="tx-file-preview">
                  <div className="tx-file-csv-icon">
                    <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                      <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>
                      <polyline points="14 2 14 8 20 8"/>
                      <line x1="16" y1="13" x2="8" y2="13"/>
                      <line x1="16" y1="17" x2="8" y2="17"/>
                    </svg>
                  </div>
                  <div className="tx-file-info">
                    <span className="tx-file-name">{selectedFile.name}</span>
                    <span className="tx-file-size">{formatFileSize(selectedFile.size)}</span>
                  </div>
                  <button
                    className="tx-file-remove"
                    onClick={(e) => { e.stopPropagation(); setSelectedFile(null); setFileResult(null) }}
                    title="Убрать файл"
                  >
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
                      <line x1="18" y1="6" x2="6" y2="18"/>
                      <line x1="6" y1="6" x2="18" y2="18"/>
                    </svg>
                  </button>
                </div>
              )}
            </div>
            <input ref={fileInputRef} type="file" accept=".csv" onChange={handleFileInputChange} style={{ display: 'none' }} />

            <div className="tx-csv-hint">
              <span className="tx-csv-hint-label">Обязательные колонки:</span>
              <code className="tx-csv-cols">party_rk · transaction_rk · real_transaction_datetime · merchant_type_code · merchant · category</code>
            </div>

            {fileResult && (
              <div className={`tx-result ${fileResult.ok ? 'success' : 'error'}`}>
                {fileResult.ok
                  ? <><CheckIcon /> Транзакции успешно загружены</>
                  : <><AlertIcon /> {fileResult.error}</>
                }
              </div>
            )}

            <button className="tx-submit-btn" onClick={handleUploadCsv} disabled={!selectedFile || uploading}>
              {uploading ? <><SpinnerIcon /> Загрузка...</> : <><UploadIcon /> Загрузить транзакции</>}
            </button>
          </div>
        )}

        
        {mode === 'manual' && (
          <div className="tx-manual-section">
            <div className="tx-rows">
              {rows.map((row, idx) => (
                <div key={row.id} className="tx-row-card">
                  <div className="tx-row-card-header">
                    <span className="tx-row-num">Транзакция #{idx + 1}</span>
                    {rows.length > 1 && (
                      <button className="tx-row-remove" onClick={() => removeRow(row.id)} title="Удалить">
                        <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
                          <line x1="18" y1="6" x2="6" y2="18"/>
                          <line x1="6" y1="6" x2="18" y2="18"/>
                        </svg>
                      </button>
                    )}
                  </div>
                  <div className="tx-row-fields">
                    <div className="tx-field">
                      <label className="tx-field-label">Партия (party_rk)</label>
                      <input className="tx-field-input" value={row.party_rk} onChange={e => updateRow(row.id, 'party_rk', e.target.value)} placeholder="PARTY-001" />
                    </div>
                    <div className="tx-field">
                      <label className="tx-field-label">ID транзакции</label>
                      <input className="tx-field-input" value={row.transaction_rk} onChange={e => updateRow(row.id, 'transaction_rk', e.target.value)} placeholder="TXN-001" />
                    </div>
                    <div className="tx-field tx-field--datetime">
                      <label className="tx-field-label">Дата и время</label>
                      <DateTimePicker value={row.real_transaction_datetime} onChange={val => updateRow(row.id, 'real_transaction_datetime', val)} />
                    </div>
                    <div className="tx-field">
                      <label className="tx-field-label">Код MCC</label>
                      <input className="tx-field-input" value={row.merchant_type_code} onChange={e => updateRow(row.id, 'merchant_type_code', e.target.value)} placeholder="5411" />
                    </div>
                    <div className="tx-field">
                      <label className="tx-field-label">Магазин / Мерчант</label>
                      <input className="tx-field-input" value={row.merchant} onChange={e => updateRow(row.id, 'merchant', e.target.value)} placeholder="magnit" />
                    </div>
                    <div className="tx-field">
                      <label className="tx-field-label">Категория</label>
                      <input className="tx-field-input" value={row.category} onChange={e => updateRow(row.id, 'category', e.target.value)} placeholder="groceries" />
                    </div>
                  </div>
                </div>
              ))}
            </div>

            {rows.length < 10 && (
              <button className="tx-add-row-btn" onClick={addRow}>
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
                  <line x1="12" y1="5" x2="12" y2="19"/>
                  <line x1="5" y1="12" x2="19" y2="12"/>
                </svg>
                Добавить транзакцию
              </button>
            )}

            {manualResult && (
              <div className={`tx-result ${manualResult.ok ? 'success' : 'error'}`}>
                {manualResult.ok
                  ? <><CheckIcon /> Транзакции успешно сохранены</>
                  : <><AlertIcon /> {manualResult.error}</>
                }
              </div>
            )}

            <button className="tx-submit-btn" onClick={handleManualSubmit} disabled={submitting}>
              {submitting ? <><SpinnerIcon /> Сохранение...</> : <><CheckIcon /> Сохранить транзакции</>}
            </button>
          </div>
        )}
      </div>

      
      <div className="tx-history-card">
        <div className="tx-history-header">
          <h2 className="tx-history-title">История транзакций</h2>
          <button className="tx-refresh-btn" onClick={() => loadTransactions(true)} disabled={txLoading} title="Обновить">
            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className={txLoading ? 'spin' : ''}>
              <polyline points="23 4 23 10 17 10"/>
              <path d="M20.49 15a9 9 0 1 1-2.12-9.36L23 10"/>
            </svg>
          </button>
        </div>

        {txLoading && transactions.length === 0 ? (
          <div className="tx-empty">
            <div className="tx-loading-dots"><span/><span/><span/></div>
          </div>
        ) : transactions.length === 0 ? (
          <div className="tx-empty">
            <svg width="36" height="36" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" className="tx-empty-icon">
              <rect x="1" y="4" width="22" height="16" rx="2" ry="2"/>
              <line x1="1" y1="10" x2="23" y2="10"/>
            </svg>
            <p className="tx-empty-text">Нет транзакций</p>
            <span className="tx-empty-hint">Загрузите CSV или добавьте вручную</span>
          </div>
        ) : (
          <>
            <div className="tx-list">
              {transactions.map(tx => (
                <div key={tx.transaction_rk} className="tx-item">
                  <div className="tx-item-left">
                    <div className="tx-item-merchant">{tx.merchant}</div>
                    <div className="tx-item-meta">
                      <span className="tx-item-category">{tx.category}</span>
                      <span className="tx-item-sep">·</span>
                      <span className="tx-item-mcc">{tx.merchant_type_code}</span>
                    </div>
                  </div>
                  <div className="tx-item-right">
                    <div className="tx-item-rk">{tx.transaction_rk}</div>
                    <div className="tx-item-date">{formatDate(tx.real_transaction_datetime)}</div>
                  </div>
                </div>
              ))}
            </div>
            {hasMore && (
              <button className="tx-load-more" onClick={() => loadTransactions(false)} disabled={txLoading}>
                {txLoading ? 'Загрузка...' : 'Загрузить ещё'}
              </button>
            )}
          </>
        )}
      </div>
    </div>
  )
}


function UploadIcon() {
  return (
    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/>
      <polyline points="17 8 12 3 7 8"/>
      <line x1="12" y1="3" x2="12" y2="15"/>
    </svg>
  )
}

function CheckIcon() {
  return (
    <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
      <polyline points="20 6 9 17 4 12"/>
    </svg>
  )
}

function AlertIcon() {
  return (
    <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
      <circle cx="12" cy="12" r="10"/>
      <line x1="12" y1="8" x2="12" y2="12"/>
      <line x1="12" y1="16" x2="12.01" y2="16"/>
    </svg>
  )
}

function SpinnerIcon() {
  return <span className="tx-spinner" />
}
