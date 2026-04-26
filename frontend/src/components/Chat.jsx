import React, { useState, useRef, useEffect } from 'react';
import { Send, User, Bot, Loader2, MessageSquare } from 'lucide-react';
import { chatWithNotes } from '../services/api';

const Chat = ({ documentId }) => {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const scrollRef = useRef(null);

  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [messages, loading]);

  const handleSend = async (e) => {
    if (e) e.preventDefault();
    if (!input.trim() || loading) return;

    const userMessage = { role: 'user', content: input };
    setMessages(prev => [...prev, userMessage]);
    setInput('');
    setLoading(true);

    try {
      const res = await chatWithNotes({
        document_id: documentId,
        question: input,
        history: messages
      });
      setMessages(prev => [...prev, { role: 'assistant', content: res.data.reply }]);
    } catch (err) {
      setMessages(prev => [...prev, { role: 'assistant', content: 'Sorry, I encountered an error. Please try again.' }]);
    } finally {
      setLoading(false);
    }
  };

  const quickPrompts = [
    "Summarize this document",
    "What are the 3 most important points?",
    "Explain the core concepts",
    "How can I study this effectively?"
  ];

  return (
    <div className="animate-fade-in" style={{ display: 'flex', flexDirection: 'column', height: 'calc(100vh - 250px)' }}>
      <div 
        ref={scrollRef}
        style={{ 
          flex: 1, 
          overflowY: 'auto', 
          padding: '1rem', 
          display: 'flex', 
          flexDirection: 'column', 
          gap: '1rem',
          marginBottom: '1rem'
        }}
      >
        {messages.length === 0 ? (
          <div style={{ textAlign: 'center', padding: '4rem', color: 'var(--muted)' }}>
            <MessageSquare size={48} style={{ margin: '0 auto 1rem', opacity: 0.3 }} />
            <h3 style={{ marginBottom: '0.5rem' }}>Ask your notes anything</h3>
            <p style={{ fontSize: '0.9rem', maxWidth: '400px', margin: '0 auto 2rem' }}>
              I can answer questions based on the document you uploaded.
            </p>
            <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'center', gap: '0.5rem' }}>
              {quickPrompts.map((prompt, idx) => (
                <button 
                  key={idx} 
                  className="btn" 
                  style={{ fontSize: '0.8rem', borderRadius: '100px' }}
                  onClick={() => { setInput(prompt); }}
                >
                  {prompt}
                </button>
              ))}
            </div>
          </div>
        ) : (
          messages.map((msg, idx) => (
            <div 
              key={idx} 
              style={{ 
                display: 'flex', 
                gap: '1rem', 
                maxWidth: '85%',
                alignSelf: msg.role === 'user' ? 'flex-end' : 'flex-start',
                flexDirection: msg.role === 'user' ? 'row-reverse' : 'row'
              }}
            >
              <div style={{ 
                width: '32px', 
                height: '32px', 
                borderRadius: '8px', 
                background: msg.role === 'user' ? 'var(--accent)' : 'var(--surface2)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                flexShrink: 0,
                color: msg.role === 'user' ? '#000' : 'var(--accent)'
              }}>
                {msg.role === 'user' ? <User size={18} /> : <Bot size={18} />}
              </div>
              <div className="card" style={{ 
                margin: 0, 
                padding: '0.75rem 1.25rem', 
                background: msg.role === 'user' ? 'var(--accent)' : 'var(--surface2)',
                color: msg.role === 'user' ? '#000' : 'var(--text)',
                borderRadius: msg.role === 'user' ? '16px 16px 4px 16px' : '16px 16px 16px 4px',
                border: 'none',
                fontWeight: msg.role === 'user' ? 500 : 400,
                fontSize: '0.95rem'
              }}>
                {msg.content}
              </div>
            </div>
          ))
        )}
        {loading && (
          <div style={{ display: 'flex', gap: '1rem', alignSelf: 'flex-start' }}>
            <div style={{ 
              width: '32px', height: '32px', borderRadius: '8px', 
              background: 'var(--surface2)', display: 'flex', 
              alignItems: 'center', justifyContent: 'center', color: 'var(--accent)'
            }}>
              <Bot size={18} />
            </div>
            <div className="card" style={{ margin: 0, padding: '0.75rem 1.25rem', background: 'var(--surface2)', border: 'none' }}>
              <Loader2 size={18} className="animate-spin" />
            </div>
          </div>
        )}
      </div>

      <form onSubmit={handleSend} style={{ display: 'flex', gap: '1rem' }}>
        <input 
          className="input"
          placeholder="Ask a question about your notes..."
          value={input}
          onChange={(e) => setInput(e.target.value)}
          disabled={loading}
          style={{ height: '50px' }}
        />
        <button className="btn btn-primary" style={{ height: '50px', width: '60px' }} disabled={loading || !input.trim()}>
          <Send size={20} />
        </button>
      </form>
    </div>
  );
};

export default Chat;
