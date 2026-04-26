import React, { useState, useEffect } from 'react';
import { 
  Calendar, 
  Layers, 
  Target, 
  MessageSquare, 
  Upload, 
  Settings,
  FileText,
  CheckCircle2,
  AlertCircle,
  Loader2
} from 'lucide-react';
import { getStatus, extractDocument } from './services/api';
import RevisionPlan from './components/RevisionPlan';
import Flashcards from './components/Flashcards';
import Quiz from './components/Quiz';
import Chat from './components/Chat';

const App = () => {
  const [activeTab, setActiveTab] = useState('plan');
  const [documentId, setDocumentId] = useState(null);
  const [filename, setFilename] = useState('');
  const [stats, setStats] = useState({ words: 0, chars: 0 });
  const [apiReady, setApiReady] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  // Settings
  const [settings, setSettings] = useState({
    numDays: 3,
    numCards: 10,
    numQuestions: 5,
    difficulty: 'Medium',
    focusArea: ''
  });

  useEffect(() => {
    checkStatus();
  }, []);

  const checkStatus = async () => {
    try {
      const res = await getStatus();
      setApiReady(res.data.api_ready);
    } catch (err) {
      console.error('API check failed', err);
      setApiReady(false);
    }
  };

  const handleFileUpload = async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    setLoading(true);
    setError(null);
    try {
      const res = await extractDocument(file);
      setDocumentId(res.data.document_id);
      setFilename(res.data.filename);
      setStats({ words: res.data.words, chars: res.data.chars });
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to upload document');
    } finally {
      setLoading(false);
    }
  };

  const tabs = [
    { id: 'plan', label: 'Revision Plan', icon: <Calendar size={18} /> },
    { id: 'flashcards', label: 'Flashcards', icon: <Layers size={18} /> },
    { id: 'quiz', label: 'Quiz', icon: <Target size={18} /> },
    { id: 'chat', label: 'Chat', icon: <MessageSquare size={18} /> },
  ];

  return (
    <div className="app-container">
      {/* Sidebar */}
      <aside className="sidebar">
        <div className="logo">
          <div className="logo-mark">SF</div>
          <span className="logo-text">StudyForge</span>
        </div>

        <div className={`status-pill ${apiReady ? 'status-ok' : 'status-err'}`}>
          {apiReady ? <CheckCircle2 size={12} /> : <AlertCircle size={12} />}
          <span>{apiReady ? 'AI Connected' : 'API Key Missing'}</span>
        </div>

        <div className="section-label">Upload</div>
        <label className="btn" style={{ width: '100%', marginBottom: '1rem' }}>
          <Upload size={18} />
          <span>{filename ? 'Change File' : 'Upload PDF/TXT'}</span>
          <input type="file" hidden accept=".pdf,.txt" onChange={handleFileUpload} />
        </label>

        {filename && (
          <div className="card" style={{ padding: '0.75rem', marginBottom: '1rem', background: 'var(--surface2)' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.5rem' }}>
              <FileText size={16} color="var(--accent)" />
              <span style={{ fontSize: '0.85rem', fontWeight: 600, overflow: 'hidden', textOverflow: 'ellipsis' }}>{filename}</span>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.75rem', color: 'var(--muted)' }}>
              <span>Words: {stats.words.toLocaleString()}</span>
              <span>Chars: {stats.chars.toLocaleString()}</span>
            </div>
          </div>
        )}

        <div className="section-label">Settings</div>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
          <div>
            <label style={{ fontSize: '0.8rem', color: 'var(--muted)', display: 'block', marginBottom: '0.4rem' }}>
              Plan Days ({settings.numDays})
            </label>
            <input 
              type="range" min="1" max="7" value={settings.numDays} 
              onChange={(e) => setSettings({...settings, numDays: parseInt(e.target.value)})}
              style={{ width: '100%' }}
            />
          </div>
          <div>
            <label style={{ fontSize: '0.8rem', color: 'var(--muted)', display: 'block', marginBottom: '0.4rem' }}>
              Flashcards ({settings.numCards})
            </label>
            <input 
              type="range" min="5" max="30" value={settings.numCards} 
              onChange={(e) => setSettings({...settings, numCards: parseInt(e.target.value)})}
              style={{ width: '100%' }}
            />
          </div>
          <div>
            <label style={{ fontSize: '0.8rem', color: 'var(--muted)', display: 'block', marginBottom: '0.4rem' }}>
              Difficulty
            </label>
            <select 
              className="input" value={settings.difficulty}
              onChange={(e) => setSettings({...settings, difficulty: e.target.value})}
            >
              <option>Easy</option>
              <option>Medium</option>
              <option>Hard</option>
            </select>
          </div>
          <div>
            <label style={{ fontSize: '0.8rem', color: 'var(--muted)', display: 'block', marginBottom: '0.4rem' }}>
              Focus Area
            </label>
            <input 
              className="input" placeholder="e.g. key dates" 
              value={settings.focusArea}
              onChange={(e) => setSettings({...settings, focusArea: e.target.value})}
            />
          </div>
        </div>
      </aside>

      {/* Main Content */}
      <main className="main-content">
        {!documentId ? (
          <div className="animate-fade-in" style={{ textAlign: 'center', paddingTop: '4rem' }}>
            <div className="page-header">
              <div className="eyebrow">StudyForge</div>
              <h1 className="page-title">Turn notes into<br />knowledge.</h1>
              <p className="page-desc">Upload a PDF or TXT file to begin your revision journey.</p>
            </div>
            
            <div className="grid" style={{ marginTop: '3rem' }}>
              <div className="card">
                <Calendar size={24} color="var(--accent)" style={{ marginBottom: '1rem' }} />
                <h3 style={{ marginBottom: '0.5rem' }}>Revision Plan</h3>
                <p style={{ fontSize: '0.9rem', color: 'var(--muted)' }}>Personalized study schedules based on your material.</p>
              </div>
              <div className="card">
                <Layers size={24} color="var(--accent)" style={{ marginBottom: '1rem' }} />
                <h3 style={{ marginBottom: '0.5rem' }}>Flashcards</h3>
                <p style={{ fontSize: '0.9rem', color: 'var(--muted)' }}>Active recall cards to test your memory.</p>
              </div>
              <div className="card">
                <Target size={24} color="var(--accent)" style={{ marginBottom: '1rem' }} />
                <h3 style={{ marginBottom: '0.5rem' }}>MCQ Quiz</h3>
                <p style={{ fontSize: '0.9rem', color: 'var(--muted)' }}>Challenge yourself with auto-generated questions.</p>
              </div>
              <div className="card">
                <MessageSquare size={24} color="var(--accent)" style={{ marginBottom: '1rem' }} />
                <h3 style={{ marginBottom: '0.5rem' }}>Study Chat</h3>
                <p style={{ fontSize: '0.9rem', color: 'var(--muted)' }}>Ask questions grounded in your notes.</p>
              </div>
            </div>
          </div>
        ) : (
          <div className="animate-fade-in">
            <nav className="tabs">
              {tabs.map(tab => (
                <div 
                  key={tab.id}
                  className={`tab ${activeTab === tab.id ? 'active' : ''}`}
                  onClick={() => setActiveTab(tab.id)}
                  style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}
                >
                  {tab.icon}
                  {tab.label}
                </div>
              ))}
            </nav>

            {loading ? (
              <div style={{ display: 'flex', justifyContent: 'center', padding: '4rem' }}>
                <Loader2 size={48} className="animate-spin" color="var(--accent)" />
              </div>
            ) : error ? (
              <div className="status-pill status-err" style={{ padding: '1rem', width: '100%', marginBottom: '2rem' }}>
                <AlertCircle size={18} />
                <span>{error}</span>
              </div>
            ) : (
              <div className="tab-content">
                {activeTab === 'plan' && <RevisionPlan documentId={documentId} settings={settings} />}
                {activeTab === 'flashcards' && <Flashcards documentId={documentId} settings={settings} />}
                {activeTab === 'quiz' && <Quiz documentId={documentId} settings={settings} />}
                {activeTab === 'chat' && <Chat documentId={documentId} />}
              </div>
            )}
          </div>
        )}
      </main>

      <style>{`
        .animate-spin {
          animation: spin 1s linear infinite;
        }
        @keyframes spin {
          from { transform: rotate(0deg); }
          to { transform: rotate(360deg); }
        }
      `}</style>
    </div>
  );
};

export default App;
