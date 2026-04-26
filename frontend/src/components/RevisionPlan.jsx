import React, { useState } from 'react';
import ReactMarkdown from 'react-markdown';
import { Download, Sparkles, Loader2 } from 'lucide-react';
import { generatePlan } from '../services/api';

const RevisionPlan = ({ documentId, settings }) => {
  const [plan, setPlan] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleGenerate = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await generatePlan({
        document_id: documentId,
        num_days: settings.numDays,
        focus_area: settings.focusArea
      });
      setPlan(res.data.plan);
    } catch (err) {
      setError('Failed to generate revision plan');
    } finally {
      setLoading(false);
    }
  };

  const handleExport = () => {
    const blob = new Blob([plan], { type: 'text/markdown' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'revision_plan.md';
    a.click();
  };

  return (
    <div className="animate-fade-in">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '2rem' }}>
        <button 
          className="btn btn-primary" 
          onClick={handleGenerate} 
          disabled={loading}
          style={{ width: '240px' }}
        >
          {loading ? <Loader2 size={18} className="animate-spin" /> : <Sparkles size={18} />}
          <span>Generate {settings.numDays}-Day Plan</span>
        </button>

        {plan && (
          <button className="btn" onClick={handleExport}>
            <Download size={18} />
            <span>Export .md</span>
          </button>
        )}
      </div>

      {error && (
        <div className="card" style={{ borderColor: 'var(--red)', color: 'var(--red)' }}>
          {error}
        </div>
      )}

      {plan ? (
        <div className="card animate-fade-in markdown-body" style={{ background: 'var(--surface2)', lineHeight: '1.7' }}>
          <ReactMarkdown>{plan}</ReactMarkdown>
        </div>
      ) : !loading && (
        <div className="card" style={{ textAlign: 'center', padding: '4rem', borderStyle: 'dashed' }}>
          <Calendar size={48} color="var(--muted)" style={{ margin: '0 auto 1.5rem', opacity: 0.5 }} />
          <h3 style={{ color: 'var(--muted)' }}>No plan generated yet</h3>
          <p style={{ color: 'var(--muted)', fontSize: '0.9rem' }}>Click the button above to create a custom study schedule.</p>
        </div>
      )}

      <style>{`
        .markdown-body h2 { margin-top: 1.5rem; margin-bottom: 1rem; color: var(--accent); }
        .markdown-body h3 { margin-top: 1.25rem; margin-bottom: 0.75rem; color: var(--text); }
        .markdown-body ul { padding-left: 1.5rem; margin-bottom: 1rem; }
        .markdown-body li { margin-bottom: 0.5rem; }
        .markdown-body hr { border: 0; border-top: 1px solid var(--border); margin: 2rem 0; }
      `}</style>
    </div>
  );
};

// Mock Calendar for the empty state icon
const Calendar = ({ size, color, style }) => (
  <svg 
    xmlns="http://www.w3.org/2000/svg" 
    width={size} height={size} 
    viewBox="0 0 24 24" fill="none" 
    stroke={color} strokeWidth="2" 
    strokeLinecap="round" strokeLinejoin="round" 
    style={style}
  >
    <rect x="3" y="4" width="18" height="18" rx="2" ry="2"></rect>
    <line x1="16" y1="2" x2="16" y2="6"></line>
    <line x1="8" y1="2" x2="8" y2="6"></line>
    <line x1="3" y1="10" x2="21" y2="10"></line>
  </svg>
);

export default RevisionPlan;
