import { useEffect, useRef, useState } from 'react'
import { BrowserRouter, NavLink, Route, Routes, useNavigate, useParams, useSearchParams } from 'react-router-dom'
import {
  Activity, AlertTriangle, ArrowRight, BarChart3, Bell, BrainCircuit,
  ChevronLeft, ChevronRight, Clock3, FileVideo,
  Database, LayoutDashboard, Menu, MessageSquareText, Plane, RefreshCw, Search, Server, Zap,
  Radar, Settings as SettingsIcon, ShieldCheck, Upload, Video, X,
} from 'lucide-react'
import {
  Area, AreaChart, BarChart, Bar, CartesianGrid, Cell, Line, LineChart,
  Pie, PieChart, ResponsiveContainer, Tooltip, XAxis, YAxis,
} from 'recharts'
import { MapContainer, Marker, Polyline, TileLayer, Popup } from 'react-leaflet'
import { api } from './services/api'

const navItems = [
  { to: '/dashboard', label: 'Overview', icon: LayoutDashboard },
  { to: '/videos/upload', label: 'Video Upload', icon: Upload },
  { to: '/videos', label: 'Video Library', icon: Video },
  { to: '/frames', label: 'Frame Analysis', icon: FileVideo },
  { to: '/alerts', label: 'Security Alerts', icon: AlertTriangle },
  { to: '/telemetry', label: 'Drone Telemetry', icon: Plane },
  { to: '/analyst', label: 'AI Security Analyst', icon: BrainCircuit },
  { to: '/summaries', label: 'Video Summaries', icon: BarChart3 },
  { to: '/settings', label: 'Settings', icon: SettingsIcon },
]

function formatTimestamp(value) {
  if (value === null || value === undefined) return '—'
  return `${Number(value).toFixed(1)}s`
}

function StatusBadge({ status }) {
  const normalized = String(status || '').toLowerCase()
  const tone = normalized.includes('high') || normalized.includes('fail')
    ? 'red'
    : normalized.includes('medium') || normalized.includes('error') || normalized.includes('low') || normalized.includes('informational')
      ? 'amber'
      : normalized.includes('complete')
        ? 'green'
        : 'blue'
  return <span className={`badge ${tone}`}>{status || 'Unknown'}</span>
}

function Loading({ text = 'Loading...' }) {
  return <div className="loading"><span className="spinner" />{text}</div>
}

function ErrorState({ error }) {
  return <div className="error-state"><AlertTriangle size={18} />{error}</div>
}

function EmptyState({ text }) {
  return <div className="empty-state">{text}</div>
}

function Shell() {
  const [mobileOpen, setMobileOpen] = useState(false)
  return (
    <div className="app-shell">
      <aside className={`sidebar ${mobileOpen ? 'open' : ''}`}>
        <div className="brand">
          <div className="brand-mark" aria-hidden="true">
            <svg viewBox="0 0 32 32">
              <circle cx="16" cy="16" r="13" />
              <path d="m16 6 8 5-8 15-8-15 8-5Z" />
              <path d="M12 12h8m-4 4v6" />
            </svg>
          </div>
          <div><strong>DRONESEC</strong><span>Security Operations</span></div>
          <button className="icon-button sidebar-close" onClick={() => setMobileOpen(false)}><X size={18} /></button>
        </div>
        <nav>
          {navItems.map(({ to, label, icon: Icon }) => (
            <NavLink key={to} to={to} end={to === '/videos'} onClick={() => setMobileOpen(false)} className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}>
              <Icon size={18} /><span>{label}</span>
            </NavLink>
          ))}
        </nav>
        <div className="sidebar-insight">
          <div className="sidebar-insight-icon"><ShieldCheck size={18} /></div>
          <div><span>OPERATIONS MODE</span><strong>Evidence first</strong></div>
          <Radar size={17} className="sidebar-radar" />
        </div>
        <div className="sidebar-footer">
          <span className="live-dot" /> Backend operational
        </div>
      </aside>
      {mobileOpen && <button className="sidebar-backdrop" aria-label="Close navigation" onClick={() => setMobileOpen(false)} />}
      <div className="main-shell">
        <header className="topbar">
          <button className="icon-button menu-button" onClick={() => setMobileOpen(true)}><Menu size={20} /></button>
          <div className="topbar-title">Drone Security Operations</div>
          <div className="topbar-actions">
            <button className="icon-button" aria-label="Notifications"><Bell size={18} /></button>
            <div className="operator"><span>OP</span><div><strong>Security Operator</strong><small>Analyst</small></div></div>
          </div>
        </header>
        <main className="content">
          <Routes>
            <Route path="/" element={<Overview />} />
            <Route path="/dashboard" element={<Overview />} />
            <Route path="/videos/upload" element={<VideoUpload />} />
            <Route path="/videos" element={<VideoLibrary />} />
            <Route path="/videos/:videoId" element={<VideoDetails />} />
            <Route path="/frames" element={<FrameAnalysis />} />
            <Route path="/alerts" element={<SecurityAlerts />} />
            <Route path="/telemetry" element={<DroneTelemetry />} />
            <Route path="/analyst" element={<AIAnalyst />} />
            <Route path="/summaries" element={<VideoSummaries />} />
            <Route path="/settings" element={<Settings />} />
          </Routes>
        </main>
      </div>
    </div>
  )
}

function PageHeader({ title, subtitle, actions }) {
  return (
    <div className="page-header">
      <div><div className="breadcrumb">Operations / {title}</div><h1>{title}</h1>{subtitle && <p>{subtitle}</p>}</div>
      {actions}
    </div>
  )
}

function StatCard({ icon: Icon, label, value, accent }) {
  return (
    <div className="stat-card">
      <div className={`stat-icon ${accent || ''}`}><Icon size={20} /></div>
      <div><span>{label}</span><strong>{value ?? 0}</strong></div>
    </div>
  )
}

function Overview() {
  const navigate = useNavigate()
  const [stats, setStats] = useState(null)
  const [error, setError] = useState('')
  useEffect(() => {
    api.get('/dashboard/stats').then(({ data }) => setStats(data)).catch(() => setError('Unable to connect to the backend.'))
  }, [])
  if (error) return <><PageHeader title="Overview" /><ErrorState error={error} /></>
  if (!stats) return <><PageHeader title="Overview" /><Loading /></>
  const objectData = Object.entries(stats.object_counts || {}).slice(0, 8).map(([name, count]) => ({ name, count }))
  const severityData = Object.entries(stats.severity_counts || {}).map(([name, count]) => ({ name, count }))
  return (
    <>
      <PageHeader title="Overview" subtitle="Real-time status across video analysis, alerts, and telemetry" />
      <section className="overview-hero">
        <div className="overview-hero-copy">
          <span className="eyebrow"><span className="live-dot" /> SECURITY OPERATIONS</span>
          <h2>Situational awareness.<br /><em>Frame by frame.</em></h2>
          <p>Review analyzed surveillance footage, supporting observations, and rule-generated alerts from one workspace.</p>
          <button className="primary-button" onClick={() => navigate('/videos/drone_sample')}>Review sample footage <ChevronRight size={16} /></button>
        </div>
        <div className="hero-caption"><span>REFERENCE FOOTAGE</span><strong>Parking area · 00:18</strong></div>
      </section>
      <div className="stats-grid">
        <StatCard icon={Video} label="Processed videos" value={stats.total_videos} accent="cyan" />
        <StatCard icon={FileVideo} label="Extracted frames" value={stats.total_extracted_frames} accent="blue" />
        <StatCard icon={Activity} label="Analyzed frames" value={stats.successful_analyses} accent="violet" />
        <StatCard icon={Search} label="People detected" value={stats.detected_people} accent="amber" />
        <StatCard icon={Plane} label="Vehicles detected" value={stats.detected_vehicles} accent="green" />
        <StatCard icon={AlertTriangle} label="Generated alerts" value={stats.total_alerts} accent="red" />
      </div>
      <div className="chart-grid">
        <div className="panel"><div className="panel-title"><span>Detected objects</span></div><div className="chart-wrap"><ResponsiveContainer><BarChart data={objectData}><CartesianGrid strokeDasharray="3 3" stroke="#302419" /><XAxis dataKey="name" tick={{ fill: '#b8a18a', fontSize: 11 }} /><YAxis tick={{ fill: '#b8a18a', fontSize: 11 }} /><Tooltip contentStyle={{ background: '#17120e', border: '1px solid #55320e', borderRadius: 8 }} /><Bar dataKey="count" fill="#ff8a00" radius={[4, 4, 0, 0]} /></BarChart></ResponsiveContainer></div></div>
        <div className="panel"><div className="panel-title"><span>Alerts by severity</span></div><div className="chart-wrap"><ResponsiveContainer><PieChart><Pie data={severityData} dataKey="count" nameKey="name" cx="50%" cy="50%" innerRadius={55} outerRadius={82} label>{severityData.map((entry, index) => <Cell key={entry.name} fill={['#ff8a00', '#f7b955', '#cf5e00', '#8d3c00'][index % 4]} />)}</Pie><Tooltip contentStyle={{ background: '#17120e', border: '1px solid #55320e', borderRadius: 8 }} /></PieChart></ResponsiveContainer></div></div>
      </div>
      <div className="three-grid">
        <div className="panel"><div className="panel-title"><span>Recent videos</span></div>{stats.recent_videos.length ? stats.recent_videos.map(v => <div className="list-row" key={v.video_id}><FileVideo size={16} /><div><strong>{v.original_name}</strong><small>{v.status}</small></div></div>) : <EmptyState text="No processed videos yet." />}</div>
        <div className="panel"><div className="panel-title"><span>Recent observations</span></div>{stats.recent_observations.length ? stats.recent_observations.map(o => <div className="list-row" key={o.observation_id}><Clock3 size={16} /><div><strong>{o.source_video}</strong><small>Frame {o.source_frame_id} · {formatTimestamp(o.timestamp_seconds)}</small></div></div>) : <EmptyState text="No observations yet." />}</div>
        <div className="panel"><div className="panel-title"><span>Recent alerts</span></div>{stats.recent_alerts.length ? stats.recent_alerts.map(a => <div className="list-row" key={a.alert_id}><AlertTriangle size={16} /><div><strong>Alert {a.alert_id}</strong><small>{a.severity} · {formatTimestamp(a.timestamp_seconds)}</small></div></div>) : <EmptyState text="No alerts generated." />}</div>
      </div>
    </>
  )
}

function VideoUpload() {
  const navigate = useNavigate()
  const [file, setFile] = useState(null)
  const [uploading, setUploading] = useState(false)
  const [status, setStatus] = useState(null)
  const [error, setError] = useState('')
  const inputRef = useRef(null)
  const stages = ['Queued', 'Extracting frames', 'Analyzing frames', 'Generating alerts', 'Completed']
  const activeStage = status
    ? stages.indexOf(status.stage === 'Completed with errors' ? 'Completed' : status.stage)
    : -1

  useEffect(() => {
    if (!status?.video_id || ['Completed', 'Completed with errors', 'Failed'].includes(status.status)) return
    let active = true
    const refreshStatus = async () => {
      try {
        const { data } = await api.get(`/videos/${status.video_id}/status`)
        if (active) {
          setStatus(data)
          setError('')
        }
      } catch (err) {
        if (active) setError(err.response?.data?.detail || 'Could not refresh video processing status.')
      }
    }
    refreshStatus()
    const timer = window.setInterval(refreshStatus, 1500)
    return () => {
      active = false
      window.clearInterval(timer)
    }
  }, [status?.video_id, status?.status])

  async function submit() {
    if (!file) return setError('Select an MP4 video first.')
    if (file.size > 500 * 1024 * 1024) return setError('The selected file exceeds 500 MB.')
    setUploading(true); setError('')
    const form = new FormData()
    form.append('file', file)
    try {
      const { data } = await api.post('/videos/upload', form)
      setStatus({ video_id: data.video_id, status: data.status, stage: 'Queued', progress: 0, total_frames: 0, successful_analyses: 0, failed_analyses: 0 })
    } catch (err) {
      setError(err.response?.data?.detail || 'Upload failed.')
    } finally { setUploading(false) }
  }

  return (
    <>
      <PageHeader title="Video Upload" subtitle="Upload and analyze surveillance video footage" />
      <div className="upload-layout">
        <div className="panel upload-panel">
          <div className={`dropzone ${file ? 'has-file' : ''}`} onDragOver={(e) => e.preventDefault()} onDrop={(e) => { e.preventDefault(); setFile(e.dataTransfer.files[0] || null) }} onClick={() => inputRef.current?.click()}>
            <input ref={inputRef} type="file" accept="video/mp4,.mp4" hidden onChange={(e) => setFile(e.target.files[0] || null)} />
            <Upload size={32} /><strong>{file ? file.name : 'Drop an MP4 video here'}</strong><span>{file ? `${(file.size / 1024 / 1024).toFixed(1)} MB` : 'or click to browse · maximum 500 MB'}</span>
          </div>
          <div className="frame-sampling-rule">
            <strong>Full-video frame coverage</strong>
            <span>Samples one frame per second from start to finish, so an N-second clip produces about N analyzed frames.</span>
          </div>
          {error && <ErrorState error={error} />}
          <button className="primary-button" disabled={uploading || !file} onClick={submit}>{uploading ? 'Uploading...' : 'Upload and analyze'}</button>
        </div>
        {status && (
          <div className="panel progress-panel">
            <div className="panel-title"><span>Processing status</span><StatusBadge status={status.status} /></div>
            <strong>{status.stage || status.status}</strong>
            <div className="progress-track"><div style={{ width: `${status.progress || 0}%` }} /></div>
            <div className="progress-meta"><span>{Math.round(status.progress || 0)}%</span><span>{status.total_frames ? `${status.successful_analyses || 0} / ${status.total_frames} frames` : `${status.successful_analyses || 0} analyzed`} · {status.failed_analyses || 0} failed</span></div>
            <p className="processing-note">
              {status.error_details
                ? status.error_details
                : status.stage === 'Queued'
                  ? 'Upload saved. Waiting for the local processing worker to start.'
                  : status.stage === 'Extracting frames'
                    ? 'Sampling frames directly at the selected interval.'
                    : status.stage === 'Analyzing frames'
                      ? 'Gemini Vision analyzes each sampled frame individually.'
                      : status.stage === 'Generating alerts'
                        ? 'Applying configured security rules to the saved observations.'
                        : status.status === 'Completed'
                          ? 'Analysis finished. Your observations are ready to inspect.'
                          : 'Processing video.'}
            </p>
            <div className="processing-steps" aria-label="Video processing stages">
              {stages.map((stage, index) => (
                <div className={index < activeStage ? 'done' : index === activeStage ? 'current' : ''} key={stage}>
                  <span>{index < activeStage ? '✓' : String(index + 1).padStart(2, '0')}</span>
                  <small>{stage}</small>
                </div>
              ))}
            </div>
            {['Completed', 'Completed with errors'].includes(status.status) && <button className="secondary-button" onClick={() => navigate(`/videos/${status.video_id}`)}>Open processed video</button>}
          </div>
        )}
      </div>
    </>
  )
}

function VideoLibrary() {
  const navigate = useNavigate()
  const [videos, setVideos] = useState([])
  const [search, setSearch] = useState('')
  const [status, setStatus] = useState('')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  useEffect(() => {
    setLoading(true)
    api.get('/videos', { params: { search, status } }).then(({ data }) => setVideos(data)).catch((e) => setError(e.message)).finally(() => setLoading(false))
  }, [search, status])
  return (
    <>
      <PageHeader title="Video Library" subtitle="Browse uploaded and processed footage" actions={<button className="primary-button compact" onClick={() => navigate('/videos/upload')}><Upload size={16} /> Upload video</button>} />
      <div className="toolbar">
        <div className="search-box"><Search size={16} /><input value={search} onChange={(e) => setSearch(e.target.value)} placeholder="Search videos" /></div>
        <select value={status} onChange={(e) => setStatus(e.target.value)}><option value="">All statuses</option><option>Completed</option><option>Completed with errors</option><option>Processing</option><option>Failed</option></select>
      </div>
      {error && <ErrorState error={error} />}
      {loading ? <Loading /> : videos.length ? <div className="video-grid">{videos.map(v => (
        <button className="video-card" key={v.video_id} onClick={() => navigate(`/videos/${v.video_id}`)}>
          <div className="video-thumb">{v.successful_analyses > 0 ? <img src={`${api.defaults.baseURL}${v.thumbnail_url || `/videos/${v.video_id}/frames/0/image`}`} alt={`Thumbnail for ${v.original_name}`} /> : <Video size={28} />}<StatusBadge status={v.status} /></div>
          <div className="video-card-body"><strong>{v.original_name}</strong><div><span>{v.total_frames || 0} frames</span><span>{v.successful_analyses || 0} analyzed</span></div><small>{v.created_at ? new Date(v.created_at).toLocaleString() : ''}</small></div>
        </button>
      ))}</div> : <EmptyState text="No videos match this filter." />}
    </>
  )
}

function VideoDetails() {
  const { videoId } = useParams()
  const navigate = useNavigate()
  const [video, setVideo] = useState(null)
  const [observations, setObservations] = useState([])
  const [summary, setSummary] = useState(null)
  const [alerts, setAlerts] = useState([])
  const [error, setError] = useState('')
  useEffect(() => {
    Promise.all([
      api.get(`/videos/${videoId}`),
      api.get(`/videos/${videoId}/observations`),
      api.get(`/videos/${videoId}/summary`).catch(() => null),
      api.get('/alerts', { params: { source_video: videoId === 'drone_sample' ? 'drone_sample.mp4' : `${videoId}.mp4` } }),
    ]).then(([v, o, s, a]) => { setVideo(v.data); setObservations(o.data); setSummary(s?.data || null); setAlerts(a.data) }).catch((e) => setError(e.response?.data?.detail || e.message))
  }, [videoId])
  if (error) return <><PageHeader title="Video Details" /><ErrorState error={error} /></>
  if (!video) return <><PageHeader title="Video Details" /><Loading /></>
  return (
    <>
      <PageHeader title="Video Details" subtitle={video.original_name} />
      <div className="details-grid">
        <div className="panel preview-panel"><video controls src={`${api.defaults.baseURL}/videos/${videoId}/preview`} /></div>
        <div className="panel info-panel"><div className="panel-title"><span>Processing information</span><StatusBadge status={video.status} /></div><dl><dt>Status</dt><dd>{video.stage}</dd><dt>Extracted frames</dt><dd>{video.total_frames}</dd><dt>Analyzed</dt><dd>{video.successful_analyses}</dd><dt>Failed</dt><dd>{video.failed_analyses}</dd><dt>Interval</dt><dd>{video.interval_seconds}s</dd></dl></div>
      </div>
      {summary && <div className="panel summary-strip"><strong>Video summary</strong><p>{summary.one_sentence_summary}</p><small>{summary.uncertainties?.length ? `Uncertainties: ${summary.uncertainties.join(' ')}` : 'No recorded uncertainties.'}</small></div>}
      <div className="panel"><div className="panel-title"><span>Analyzed frames</span><span className="muted">{observations.length} observations</span></div><div className="mini-frame-grid">{observations.map(o => <button key={o.observation_id} onClick={() => navigate(`/frames?video=${videoId}&frame=${o.source_frame_id}`)}><img src={`${api.defaults.baseURL}/videos/${videoId}/frames/${o.source_frame_id}/image`} alt={`Frame ${o.source_frame_id}`} /><span>{formatTimestamp(o.timestamp_seconds)} · Frame {o.source_frame_id}</span></button>)}</div></div>
      {alerts.length > 0 && <div className="panel"><div className="panel-title"><span>Related alerts</span></div>{alerts.map(a => <div className="list-row" key={a.alert_id}><AlertTriangle size={16} /><div><strong>Alert {a.alert_id}</strong><small>{a.severity} · {a.message}</small></div></div>)}</div>}
    </>
  )
}

function FrameAnalysis() {
  const [searchParams] = useSearchParams()
  const [videos, setVideos] = useState([])
  const [videoId, setVideoId] = useState(() => searchParams.get('video') || '')
  const [frames, setFrames] = useState([])
  const [selected, setSelected] = useState(null)
  const [search, setSearch] = useState('')
  const [activity, setActivity] = useState('')
  useEffect(() => {
    api.get('/videos').then(({ data }) => {
      setVideos(data)
      setVideoId((current) => current || data[0]?.video_id || '')
    })
  }, [])
  useEffect(() => {
    if (!videoId) return
    api.get(`/videos/${videoId}/observations`).then(({ data }) => {
      setFrames(data)
      const requestedFrame = Number(searchParams.get('frame'))
      setSelected(data.find((frame) => frame.source_frame_id === requestedFrame) || data[0] || null)
    }).catch(() => setFrames([]))
  }, [videoId, searchParams])
  const filtered = frames.filter((f) => {
    const haystack = [...(f.objects || []), ...(f.activities || []), f.scene_description || ''].join(' ').toLowerCase()
    return haystack.includes(search.toLowerCase()) && (!activity || (f.activities || []).join(' ').toLowerCase().includes(activity.toLowerCase()))
  })
  const currentIndex = selected ? frames.findIndex((f) => f.source_frame_id === selected.source_frame_id) : -1
  const move = (delta) => { const next = frames[currentIndex + delta]; if (next) setSelected(next) }
  return (
    <>
      <PageHeader title="Frame Analysis" subtitle="Investigate individual extracted frames" />
      <div className="toolbar">
        <select value={videoId} onChange={(e) => setVideoId(e.target.value)}><option value="">Select video</option>{videos.map(v => <option key={v.video_id} value={v.video_id}>{v.original_name}</option>)}</select>
        <div className="search-box"><Search size={16} /><input value={search} onChange={(e) => setSearch(e.target.value)} placeholder="Search detected object" /></div>
        <input className="text-input" value={activity} onChange={(e) => setActivity(e.target.value)} placeholder="Filter activity" />
      </div>
      <div className="frame-layout">
        <div className="frame-gallery">{filtered.length ? filtered.map(f => (
          <button className={`frame-card ${selected?.source_frame_id === f.source_frame_id ? 'selected' : ''}`} key={f.observation_id} onClick={() => setSelected(f)}>
            <img src={`${api.defaults.baseURL}/videos/${videoId}/frames/${f.source_frame_id}/image`} alt={`Frame ${f.source_frame_id}`} loading="lazy" />
            <div><strong>Frame {f.source_frame_id}</strong><span>{formatTimestamp(f.timestamp_seconds)}</span><small>{(f.activities || []).join(', ') || 'No activity detected'}</small></div>
          </button>
        )) : <EmptyState text="No frames match the filters." />}</div>
        {selected && <aside className="frame-detail"><div className="detail-nav"><button className="icon-button" disabled={currentIndex <= 0} onClick={() => move(-1)}><ChevronLeft size={18} /></button><span>Frame {selected.source_frame_id}</span><button className="icon-button" disabled={currentIndex >= frames.length - 1} onClick={() => move(1)}><ChevronRight size={18} /></button></div><img src={`${api.defaults.baseURL}/videos/${videoId}/frames/${selected.source_frame_id}/image`} alt={`Frame ${selected.source_frame_id}`} /><dl><dt>Timestamp</dt><dd>{formatTimestamp(selected.timestamp_seconds)}</dd><dt>People count</dt><dd>{selected.people_count ?? 'Unknown'}</dd><dt>Objects</dt><dd>{(selected.objects || []).join(', ') || 'None recorded'}</dd><dt>Vehicles</dt><dd>{(selected.vehicles || []).join(', ') || 'None recorded'}</dd><dt>Animals</dt><dd>{(selected.animals || []).join(', ') || 'None recorded'}</dd><dt>Activities</dt><dd>{(selected.activities || []).join(', ') || 'None recorded'}</dd><dt>Scene</dt><dd>{selected.scene_description}</dd><dt>Uncertainties</dt><dd>{(selected.uncertainties || []).join(' ') || 'None recorded'}</dd></dl></aside>}
      </div>
    </>
  )
}

function SecurityAlerts() {
  const [alerts, setAlerts] = useState([])
  const [selectedId, setSelectedId] = useState(null)
  const [selected, setSelected] = useState(null)
  const [severity, setSeverity] = useState('')
  const [loading, setLoading] = useState(true)
  const [detailLoading, setDetailLoading] = useState(false)
  const [error, setError] = useState('')
  const navigate = useNavigate()
  useEffect(() => {
    setLoading(true)
    api.get('/alerts', { params: { severity } }).then(({ data }) => { setAlerts(data); setSelectedId(data[0]?.alert_id ?? null) }).catch((e) => setError(e.message)).finally(() => setLoading(false))
  }, [severity])
  useEffect(() => {
    if (selectedId === null) {
      setSelected(null)
      return
    }
    setDetailLoading(true)
    api.get(`/alerts/${selectedId}`)
      .then(({ data }) => setSelected(data))
      .catch((e) => setError(e.response?.data?.detail || e.message))
      .finally(() => setDetailLoading(false))
  }, [selectedId])
  return (
    <>
      <PageHeader title="Security Alerts" subtitle="Investigate rule-generated security events" />
      <div className="toolbar"><select value={severity} onChange={(e) => setSeverity(e.target.value)}><option value="">All severities</option><option>High</option><option>Medium</option><option>Low</option><option>Informational</option></select></div>
      {error && <ErrorState error={error} />}
      {loading ? <Loading /> : (
        <div className="alert-layout">
          <div className="panel table-panel"><div className="table-scroll"><table><thead><tr><th>ID</th><th>Source</th><th>Frame</th><th>Time</th><th>Rule</th><th>Severity</th></tr></thead><tbody>{alerts.map(a => <tr className={selectedId === a.alert_id ? 'selected-row' : ''} key={a.alert_id} onClick={() => setSelectedId(a.alert_id)}><td>#{a.alert_id}</td><td>{a.source_video}</td><td>{a.source_frame_id}</td><td>{formatTimestamp(a.timestamp_seconds)}</td><td>{a.rule}</td><td><StatusBadge status={a.severity} /></td></tr>)}</tbody></table></div>{alerts.length === 0 && <EmptyState text="No security alerts match this filter." />}</div>
          {detailLoading ? <aside className="panel"><Loading text="Loading alert evidence..." /></aside> : selected && <aside className="panel alert-detail"><div className="panel-title"><span>Alert #{selected.alert_id}</span><StatusBadge status={selected.severity} /></div>{selected.simulated && <p className="simulated-label">Simulated test evidence — do not interpret as a real-world incident</p>}<dl><dt>Source video</dt><dd>{selected.source_video}</dd><dt>Frame</dt><dd>{selected.source_frame_id}</dd><dt>Timestamp</dt><dd>{formatTimestamp(selected.timestamp_seconds)}</dd><dt>Triggered rule</dt><dd>{selected.rule}</dd><dt>Message</dt><dd>{selected.message}</dd><dt>Observation</dt><dd>{selected.observation?.scene_description || 'No linked observation found.'}</dd>{selected.telemetry && <><dt>Telemetry</dt><dd>{formatTimestamp(selected.telemetry.timestamp_seconds)} · altitude {selected.telemetry.altitude} m · speed {selected.telemetry.speed} m/s (simulated)</dd></>}</dl>{selected.observation?.observation_id && !selected.simulated && <img className="alert-image" src={`${api.defaults.baseURL}/observations/${selected.observation.observation_id}/image`} alt={`Evidence frame ${selected.source_frame_id}`} />}{selected.simulated && <p className="muted simulated-empty">No real frame image is attached to this simulated test record.</p>}<button className="primary-button" onClick={() => navigate('/analyst')}>Investigate with AI agent</button></aside>}
        </div>
      )}
    </>
  )
}

function TelemetryTimeline({ title, unit, data, dataKey, color, icon: Icon }) {
  const firstValue = data.length ? Number(data[0][dataKey]) : null
  const lastValue = data.length ? Number(data[data.length - 1][dataKey]) : null
  const change = firstValue === null || lastValue === null ? null : lastValue - firstValue
  const gradientId = `telemetry-${dataKey}-fill`

  return (
    <article className="panel telemetry-chart-card">
      <div className="panel-title telemetry-chart-title">
        <div className="telemetry-chart-label">
          <span className="telemetry-chart-icon" style={{ color }}><Icon size={17} /></span>
          <div><strong>{title}</strong><span>Route profile · {unit}</span></div>
        </div>
        <div className="telemetry-current">
          <strong>{lastValue === null ? '—' : `${lastValue.toFixed(1)} ${unit}`}</strong>
          <span>LAST POINT</span>
        </div>
      </div>
      <div className="telemetry-chart-meta">
        <span><i style={{ backgroundColor: color }} /> SIMULATED ROUTE</span>
        <strong className={change > 0 ? 'positive' : change < 0 ? 'negative' : ''}>
          {change === null ? 'No route data' : `${change > 0 ? '+' : ''}${change.toFixed(1)} ${unit} from start`}
        </strong>
      </div>
      <div className="chart-wrap telemetry-chart-wrap">
        <ResponsiveContainer>
          <AreaChart data={data} margin={{ top: 8, right: 12, bottom: 0, left: 0 }}>
            <defs>
              <linearGradient id={gradientId} x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stopColor={color} stopOpacity={0.3} />
                <stop offset="95%" stopColor={color} stopOpacity={0.015} />
              </linearGradient>
            </defs>
            <CartesianGrid vertical={false} strokeDasharray="3 5" stroke="#382a1d" />
            <XAxis
              dataKey="time"
              tick={{ fill: '#a9957f', fontSize: 10 }}
              tickFormatter={(value) => `${value}s`}
              axisLine={{ stroke: '#554332' }}
              tickLine={false}
              minTickGap={24}
            />
            <YAxis
              tick={{ fill: '#a9957f', fontSize: 10 }}
              axisLine={false}
              tickLine={false}
              tickFormatter={(value) => Number(value).toFixed(0)}
              width={34}
            />
            <Tooltip
              labelFormatter={(value) => `${value}s into route`}
              formatter={(value) => [`${Number(value).toFixed(1)} ${unit}`, title]}
              contentStyle={{ background: '#19140f', border: '1px solid #68451f', borderRadius: 8, color: '#f4e5d2', boxShadow: '0 10px 28px rgba(0,0,0,.4)' }}
              labelStyle={{ color: '#bda88e', fontSize: 11, marginBottom: 4 }}
              itemStyle={{ color: '#f4e5d2', fontSize: 12 }}
              cursor={{ stroke: color, strokeDasharray: '4 4', opacity: 0.45 }}
            />
            <Area
              type="monotone"
              dataKey={dataKey}
              stroke={color}
              strokeWidth={2.5}
              strokeLinecap="round"
              fill={`url(#${gradientId})`}
              activeDot={{ r: 5, fill: '#17110b', stroke: color, strokeWidth: 2 }}
              isAnimationActive
              animationDuration={1400}
              animationEasing="ease-out"
            />
          </AreaChart>
        </ResponsiveContainer>
      </div>
    </article>
  )
}

function DroneTelemetry() {
  const [data, setData] = useState(null)
  const [error, setError] = useState('')
  useEffect(() => { api.get('/telemetry/flight-path').then(({ data }) => setData(data)).catch((e) => setError(e.response?.data?.detail || e.message)) }, [])
  if (error) return <><PageHeader title="Drone Telemetry" /><ErrorState error={error} /></>
  if (!data) return <><PageHeader title="Drone Telemetry" /><Loading /></>
  const records = data.flight_path || []
  const center = records.length ? [records[0].latitude, records[0].longitude] : [17, 78]
  const positions = records.map((r) => [r.latitude, r.longitude])
  const altitudeData = records.map((r) => ({ time: r.timestamp_seconds, altitude: r.altitude }))
  const speedData = records.map((r) => ({ time: r.timestamp_seconds, speed: r.speed }))
  return (
    <>
      <PageHeader title="Drone Telemetry" subtitle="Simulated telemetry and placeholder flight-path coordinates" />
      <div className="simulation-banner"><AlertTriangle size={16} /><span><strong>SIMULATED DATA</strong> — coordinates and telemetry values are placeholders, not real drone locations.</span></div>
      <div className="telemetry-grid">
        <div className="panel map-panel"><div className="panel-title"><span>Flight-path map</span></div><MapContainer center={center} zoom={15} scrollWheelZoom={false} className="telemetry-map"><TileLayer attribution="&copy; OpenStreetMap" url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png" />{positions.length > 0 && <Polyline positions={positions} color="#ff8a00" />}{records.map((r) => <Marker key={r.telemetry_id} position={[r.latitude, r.longitude]}><Popup>{r.timestamp_seconds}s · Simulated</Popup></Marker>)}</MapContainer></div>
        <div className="panel coordinate-panel"><div className="panel-title"><span>Flight-path coordinates</span></div><div className="coordinate-list">{records.slice(-8).map(r => <div key={r.telemetry_id}><strong>{formatTimestamp(r.timestamp_seconds)}</strong><span>{r.latitude.toFixed(5)}, {r.longitude.toFixed(5)}</span></div>)}</div></div>
      </div>
      <div className="chart-grid telemetry-chart-grid">
        <TelemetryTimeline title="Altitude timeline" unit="m" data={altitudeData} dataKey="altitude" color="#ff9a24" icon={Activity} />
        <TelemetryTimeline title="Speed timeline" unit="m/s" data={speedData} dataKey="speed" color="#ffc06a" icon={Plane} />
      </div>
    </>
  )
}

function AIAnalyst() {
  const [sessionId, setSessionId] = useState(() => `security-session-${Date.now()}`)
  const [videos, setVideos] = useState([])
  const [selectedVideoId, setSelectedVideoId] = useState('')
  const [videoLoading, setVideoLoading] = useState(true)
  const [videoError, setVideoError] = useState('')
  const [videoSummary, setVideoSummary] = useState(null)
  const [telemetry, setTelemetry] = useState([])
  const [contextLoading, setContextLoading] = useState(false)
  const [contextError, setContextError] = useState('')
  const [messages, setMessages] = useState([])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const chatEnd = useRef(null)
  const selectedVideo = videos.find((video) => video.video_id === selectedVideoId)
  const telemetryChartData = telemetry.map((record) => ({
    time: record.timestamp_seconds,
    altitude: record.altitude,
    speed: record.speed,
  }))

  useEffect(() => {
    let active = true
    api.get('/videos')
      .then(({ data }) => {
        if (!active) return
        const readyVideos = data.filter((video) =>
          ['Completed', 'Completed with errors'].includes(video.status)
          && video.successful_analyses > 0
        )
        setVideos(readyVideos)
        if (readyVideos.length) {
          setSelectedVideoId(readyVideos[0].video_id)
          setVideoSummary(null)
          setTelemetry([])
          setContextLoading(true)
          setContextError('')
          setMessages([{
            role: 'assistant',
            text: `I'm focused on ${readyVideos[0].original_name}. Ask about its observations, timeline, or alerts.`,
            time: new Date(),
          }])
        }
      })
      .catch((e) => {
        if (active) setVideoError(e.response?.data?.detail || 'Could not load analyzed videos.')
      })
      .finally(() => {
        if (active) setVideoLoading(false)
      })
    return () => { active = false }
  }, [])

  useEffect(() => {
    if (!selectedVideo) return undefined
    let active = true
    Promise.all([
      api.get(`/videos/${selectedVideo.video_id}/summary`),
      api.get('/telemetry', { params: { source_video: selectedVideo.source_video } }),
    ])
      .then(([summaryResponse, telemetryResponse]) => {
        if (!active) return
        setVideoSummary(summaryResponse.data)
        setTelemetry(telemetryResponse.data.records || [])
      })
      .catch((e) => {
        if (active) setContextError(e.response?.data?.detail || "Could not load this video's analysis context.")
      })
      .finally(() => {
        if (active) setContextLoading(false)
      })
    return () => { active = false }
  }, [selectedVideo])

  useEffect(() => {
    const node = chatEnd.current
    if (!node) return undefined
    const frame = requestAnimationFrame(() => node.scrollIntoView({ behavior: 'smooth' }))
    return () => cancelAnimationFrame(frame)
  }, [messages, loading])
  async function send(message = input) {
    if (!selectedVideoId || !message.trim() || loading) return
    const question = message.trim()
    setMessages((m) => [...m, { role: 'user', text: question, time: new Date() }])
    setInput(''); setLoading(true); setError('')
    try {
      const { data } = await api.post('/agent/chat', {
        message: question,
        session_id: sessionId,
        video_id: selectedVideoId,
      })
      setMessages((m) => [...m, { role: 'assistant', text: data.response, time: new Date() }])
    } catch (e) { setError(e.response?.data?.detail || 'The AI analyst is unavailable.') }
    finally { setLoading(false) }
  }
  function selectVideo(videoId) {
    const video = videos.find((item) => item.video_id === videoId)
    if (!video) return
    setSelectedVideoId(videoId)
    setVideoSummary(null)
    setTelemetry([])
    setContextLoading(true)
    setContextError('')
    setSessionId(`security-session-${Date.now()}`)
    setMessages([{
      role: 'assistant',
      text: `I'm focused on ${video.original_name}. Ask about its observations, timeline, or alerts.`,
      time: new Date(),
    }])
    setInput('')
    setError('')
  }
  function startNewInvestigation() {
    setSessionId(`security-session-${Date.now()}`)
    setMessages(selectedVideo ? [{
      role: 'assistant',
      text: `New investigation started for ${selectedVideo.original_name}. What would you like to know?`,
      time: new Date(),
    }] : [])
    setInput('')
    setError('')
  }
  const suggestions = [
    'Summarize this video in three key moments.',
    'What people, vehicles, or activities were observed?',
    'What happens around the middle of this video?',
    'Were any security alerts generated for this video?',
  ]
  return (
    <>
      <PageHeader title="AI Security Analyst" subtitle="Ask questions about one selected, analyzed video" />
      <div className="panel analyst-video-context">
        <div className="analyst-video-picker">
          <label htmlFor="analyst-video-select">ACTIVE VIDEO</label>
          <select
            id="analyst-video-select"
            className="analyst-video-select"
            value={selectedVideoId}
            onChange={(event) => selectVideo(event.target.value)}
            disabled={videoLoading || videos.length === 0 || loading}
          >
            {videoLoading && <option value="">Loading analyzed videos...</option>}
            {!videoLoading && videos.length === 0 && <option value="">No analyzed videos available</option>}
            {videos.map((video) => (
              <option key={video.video_id} value={video.video_id}>{video.original_name}</option>
            ))}
          </select>
          {selectedVideo && <span>Only this clip's observations are sent as evidence to the Analyst.</span>}
        </div>
        {selectedVideo && (
          <div className="analyst-video-metrics">
            <div><span>Frames analyzed</span><strong>{videoSummary?.total_frames_analyzed ?? selectedVideo.successful_analyses}</strong></div>
            <div><span>Sampling interval</span><strong>{selectedVideo.interval_seconds}s</strong></div>
            <div><span>Clip duration</span><strong>{selectedVideo.duration_seconds ? formatTimestamp(selectedVideo.duration_seconds) : 'Recorded'}</strong></div>
          </div>
        )}
        {videoError && <ErrorState error={videoError} />}
        {contextError && <ErrorState error={contextError} />}
        {selectedVideo && videoSummary?.objects_detected?.length > 0 && (
          <div className="analyst-detections">
            <span>DETECTED IN THIS VIDEO</span>
            {videoSummary.objects_detected.slice(0, 6).map((object) => <span className="detection-chip" key={object}>{object}</span>)}
            {videoSummary.objects_detected.length > 6 && <span className="detection-chip">+{videoSummary.objects_detected.length - 6}</span>}
          </div>
        )}
        {selectedVideo && telemetryChartData.length > 0 && (
          <div className="analyst-telemetry">
            <div className="analyst-telemetry-heading">FLIGHT TELEMETRY <span>SIMULATED</span></div>
            <div className="analyst-telemetry-grid">
              <div className="analyst-mini-chart">
                <strong>Altitude timeline</strong>
                <div className="analyst-chart-wrap">
                  <ResponsiveContainer>
                    <LineChart data={telemetryChartData}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#302419" />
                      <XAxis dataKey="time" tick={{ fill: '#b8a18a', fontSize: 9 }} />
                      <YAxis tick={{ fill: '#b8a18a', fontSize: 9 }} width={28} />
                      <Tooltip />
                      <Line type="monotone" dataKey="altitude" stroke="#ff8a00" strokeWidth={2} dot={false} />
                    </LineChart>
                  </ResponsiveContainer>
                </div>
              </div>
              <div className="analyst-mini-chart">
                <strong>Speed timeline</strong>
                <div className="analyst-chart-wrap">
                  <ResponsiveContainer>
                    <LineChart data={telemetryChartData}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#302419" />
                      <XAxis dataKey="time" tick={{ fill: '#b8a18a', fontSize: 9 }} />
                      <YAxis tick={{ fill: '#b8a18a', fontSize: 9 }} width={28} />
                      <Tooltip />
                      <Line type="monotone" dataKey="speed" stroke="#ffb347" strokeWidth={2} dot={false} />
                    </LineChart>
                  </ResponsiveContainer>
                </div>
              </div>
            </div>
          </div>
        )}
        {selectedVideo && !contextLoading && !telemetryChartData.length && (
          <div className="analyst-no-telemetry">No telemetry is linked to this video; answers will use its analyzed frames and alerts.</div>
        )}
      </div>
      <div className="analyst-layout">
        <aside className="panel session-panel">
          <div className="session-art">
            <div className="session-emblem"><Radar size={27} /></div>
            <span>SECURITY INTELLIGENCE</span>
            <h2>Clip investigation</h2>
            <p>{selectedVideo ? `Questions are grounded in ${selectedVideo.original_name}.` : 'Select a completed video to begin.'}</p>
            <div className="session-memory"><span className="live-dot" /> SESSION CONTEXT ENABLED</div>
          </div>
          <div className="session-controls">
            <label>SESSION ID<input value={sessionId} onChange={(e) => setSessionId(e.target.value)} /></label>
            <button className="secondary-button" onClick={startNewInvestigation} disabled={!selectedVideo}>Start new investigation</button>
          </div>
        </aside>
        <div className="panel chat-panel"><div className="chat-messages">
          {messages.map((m, i) => <div className={`chat-message ${m.role}`} key={i}><div className="avatar">{m.role === 'assistant' ? <BrainCircuit size={16} /> : 'OP'}</div><div><div className="message-meta"><strong>{m.role === 'assistant' ? 'Security Analyst' : 'Operator'}</strong><span>{m.time.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}</span></div><p>{m.text}</p></div></div>)}
          {!videoLoading && videos.length === 0 && <EmptyState text="Upload and analyze a video before asking the Analyst about it." />}
          {loading && <div className="chat-message assistant"><div className="avatar"><BrainCircuit size={16} /></div><div className="typing"><span /><span /><span /></div></div>}
          <div ref={chatEnd} />
        </div>
          {error && <ErrorState error={error} />}
          <div className="follow-up-row">{suggestions.map(s => <button key={s} onClick={() => send(s)} disabled={!selectedVideo || loading}>{s}</button>)}</div>
          <div className="chat-input"><input value={input} onChange={(e) => setInput(e.target.value)} onKeyDown={(e) => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); send() } }} placeholder={selectedVideo ? `Ask about ${selectedVideo.original_name}...` : 'Select an analyzed video to enable questions'} disabled={!selectedVideo || loading} /><button className="send-button" onClick={() => send()} disabled={!selectedVideo || loading || !input.trim()}><MessageSquareText size={18} /></button></div>
        </div>
      </div>
    </>
  )
}

function VideoSummaries() {
  const [videos, setVideos] = useState([])
  const [loading, setLoading] = useState(true)
  useEffect(() => { api.get('/videos').then(async ({ data }) => { const summaries = await Promise.all(data.map(async (v) => { try { return (await api.get(`/videos/${v.video_id}/summary`)).data } catch { return null } })); setVideos(summaries.filter(Boolean)) }).finally(() => setLoading(false)) }, [])
  return (
    <>
      <PageHeader title="Video Summaries" subtitle="Summaries derived from stored frame observations" />
      {loading ? <Loading /> : videos.length ? <div className="summary-grid">{videos.map(s => <div className="panel summary-card" key={s.video_id}><div className="panel-title"><span>{s.video_name}</span><StatusBadge status={s.summary_type} /></div><p>{s.one_sentence_summary}</p><dl><dt>Analyzed frames</dt><dd>{s.total_frames_analyzed}</dd><dt>Observation range</dt><dd>{formatTimestamp(s.observation_start_seconds)} – {formatTimestamp(s.observation_end_seconds)}</dd><dt>Detected objects</dt><dd>{s.objects_detected.join(', ') || 'None recorded'}</dd><dt>Activities</dt><dd>{s.activities_detected.join(', ') || 'None recorded'}</dd><dt>Uncertainties</dt><dd>{s.uncertainties.join(' ') || 'None recorded'}</dd></dl></div>)}</div> : <EmptyState text="No processed video summaries are available." />}
    </>
  )
}

function Settings() {
  const navigate = useNavigate()
  const [settings, setSettings] = useState(null)
  const [error, setError] = useState('')
  const [health, setHealth] = useState(null)
  const [healthError, setHealthError] = useState('')
  const [healthLoading, setHealthLoading] = useState(false)
  const [healthCheckedAt, setHealthCheckedAt] = useState(null)

  useEffect(() => {
    let active = true
    api.get('/settings')
      .then(({ data }) => { if (active) setSettings(data) })
      .catch((e) => { if (active) setError(e.response?.data?.detail || e.message) })
    api.get('/health')
      .then(({ data }) => {
        if (active) {
          setHealth(data)
          setHealthCheckedAt(new Date())
        }
      })
      .catch((e) => { if (active) setHealthError(e.response?.data?.detail || e.message) })
    return () => { active = false }
  }, [])

  async function checkHealth() {
    setHealthLoading(true)
    setHealthError('')
    try {
      const { data } = await api.get('/health')
      setHealth(data)
      setHealthCheckedAt(new Date())
    } catch (e) {
      setHealthError(e.response?.data?.detail || e.message)
    } finally {
      setHealthLoading(false)
    }
  }

  if (error) return <><PageHeader title="Settings" /><ErrorState error={error} /></>
  if (!settings) return <><PageHeader title="Settings" /><Loading /></>
  const coreHealthy = health?.status === 'healthy'
  const serviceRows = [
    { label: 'Backend API', detail: 'Health endpoint', connected: Boolean(health), icon: Server },
    { label: 'Database', detail: health?.database || 'Waiting for check', connected: health?.database === 'Connected', icon: Database },
    { label: 'Gemini Vision', detail: health?.gemini_configured ? settings.gemini_model : 'API key not configured', connected: Boolean(health?.gemini_configured), icon: BrainCircuit },
  ]

  return (
    <>
      <PageHeader title="Settings" subtitle="System health, processing policy, and workspace shortcuts" />
      <div className="settings-feature-grid">
        <section className="panel settings-health-card">
          <div className="panel-title">
            <span><Activity size={17} /> System health</span>
            <button className="secondary-button settings-check-button" onClick={checkHealth} disabled={healthLoading}>
              <RefreshCw size={14} className={healthLoading ? 'settings-refreshing' : ''} />
              {healthLoading ? 'Checking...' : 'Run check'}
            </button>
          </div>
          <div className={`settings-health-banner ${health ? (coreHealthy ? 'healthy' : 'degraded') : 'waiting'}`}>
            <div className="settings-health-orb"><Activity size={19} /></div>
            <div>
              <strong>{health ? (coreHealthy ? 'Core services operational' : 'Service needs attention') : 'Checking services...'}</strong>
              <span>{healthCheckedAt ? `Last checked ${healthCheckedAt.toLocaleTimeString()}` : 'Checking API and database connectivity'}</span>
            </div>
            {health && <span className="settings-health-badge">{coreHealthy ? 'OPERATIONAL' : 'DEGRADED'}</span>}
          </div>
          <div className="settings-service-grid">
            {serviceRows.map(({ label, detail, connected, icon: Icon }) => (
              <div className="settings-service" key={label}>
                <span className="settings-service-icon"><Icon size={16} /></span>
                <div><strong>{label}</strong><span>{detail}</span></div>
                <span className={`settings-service-state ${connected ? 'connected' : health ? 'disconnected' : 'pending'}`}>
                  {connected ? 'Ready' : health ? 'Check' : '—'}
                </span>
              </div>
            ))}
          </div>
          {healthError && <div className="settings-health-error"><AlertTriangle size={14} /> Health check failed: {healthError}</div>}
        </section>

        <section className="panel settings-processing-card">
          <div className="panel-title"><span><FileVideo size={17} /> Video processing</span><span className="settings-policy-tag">FULL DURATION</span></div>
          <div className="settings-sampling-callout">
            <div className="settings-sampling-icon"><Activity size={19} /></div>
            <div><span>FRAME SAMPLING</span><strong>{settings.frame_extraction_interval_seconds} frame / second</strong><small>Samples from the start to the end of each video.</small></div>
          </div>
          <div className="settings-facts">
            <div><span>Maximum upload</span><strong>500 MB</strong></div>
            <div><span>Accepted format</span><strong>MP4 video</strong></div>
            <div><span>Analysis mode</span><strong>Per sampled frame</strong></div>
          </div>
          <button className="settings-action-link" onClick={() => navigate('/videos/upload')}>Upload a video <ArrowRight size={15} /></button>
        </section>
      </div>
      <div className="settings-grid settings-secondary-grid">
        <section className="panel settings-info-card">
          <div className="panel-title"><span><BrainCircuit size={17} /> AI integration</span></div>
          <div className="settings-info-body">
            <div className="settings-model-name"><span>ACTIVE MODEL</span><strong>{settings.gemini_model}</strong></div>
            <p>{!health ? 'Checking AI service configuration.' : health.gemini_configured ? 'Vision analysis is configured and ready for frame processing.' : 'Add GOOGLE_API_KEY to the backend environment to enable AI frame analysis.'}</p>
            <div className={`settings-config-state ${!health ? 'pending' : health.gemini_configured ? 'connected' : 'disconnected'}`}>
              <span className="live-dot" /> {!health ? 'Checking configuration' : health.gemini_configured ? 'API credentials detected' : 'Configuration required'}
            </div>
          </div>
        </section>
        <section className="panel settings-info-card">
          <div className="panel-title"><span><Database size={17} /> Application</span></div>
          <dl className="settings-app-details">
            <dt>Platform</dt><dd>{settings.application}</dd>
            <dt>Database file</dt><dd>{settings.database_path}</dd>
            <dt>Project</dt><dd>{settings.project_root}</dd>
          </dl>
        </section>
        <section className="panel settings-info-card settings-shortcuts-card">
          <div className="panel-title"><span><Zap size={17} /> Quick access</span></div>
          <div className="settings-shortcuts">
            <button onClick={() => navigate('/videos/upload')}><Upload size={16} /><span><strong>Upload video</strong><small>Start a new analysis</small></span><ArrowRight size={15} /></button>
            <button onClick={() => navigate('/videos')}><Video size={16} /><span><strong>Video library</strong><small>Browse processed clips</small></span><ArrowRight size={15} /></button>
            <button onClick={() => navigate('/analyst')}><BrainCircuit size={16} /><span><strong>AI Analyst</strong><small>Ask about a video</small></span><ArrowRight size={15} /></button>
          </div>
        </section>
      </div>
    </>
  )
}

export default function App() {
  return (
    <BrowserRouter>
      <Shell />
    </BrowserRouter>
  )
}
