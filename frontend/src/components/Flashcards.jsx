import React, { useState } from 'react';
import { 
  ChevronLeft, 
  ChevronRight, 
  RotateCcw, 
  Shuffle, 
  Download,
  Sparkles,
  Loader2,
  Layers
} from 'lucide-react';
import { generateFlashcards as apiGenerateFlashcards } from '../services/api';

const Flashcards = ({ documentId, settings }) => {
  const [cards, setCards] = useState([]);
  const [currentIndex, setCurrentIndex] = useState(0);
  const [showAnswer, setShowAnswer] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleGenerate = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await apiGenerateFlashcards({
        document_id: documentId,
        num_cards: settings.numCards
      });
      setCards(res.data.flashcards);
      setCurrentIndex(0);
      setShowAnswer(false);
    } catch (err) {
      setError('Failed to generate flashcards');
    } finally {
      setLoading(false);
    }
  };

  const handleNext = () => {
    if (currentIndex < cards.length - 1) {
      setCurrentIndex(currentIndex + 1);
      setShowAnswer(false);
    }
  };

  const handlePrev = () => {
    if (currentIndex > 0) {
      setCurrentIndex(currentIndex - 1);
      setShowAnswer(false);
    }
  };

  const handleShuffle = () => {
    const shuffled = [...cards].sort(() => Math.random() - 0.5);
    setCards(shuffled);
    setCurrentIndex(0);
    setShowAnswer(false);
  };

  const handleExport = () => {
    const csvContent = "data:text/csv;charset=utf-8," 
      + "Topic,Question,Answer\n"
      + cards.map(c => `"${c.topic}","${c.question}","${c.answer}"`).join("\n");
    const encodedUri = encodeURI(csvContent);
    const link = document.createElement("a");
    link.setAttribute("href", encodedUri);
    link.setAttribute("download", "flashcards.csv");
    document.body.appendChild(link);
    link.click();
  };

  if (!cards.length && !loading) {
    return (
      <div className="card" style={{ textAlign: 'center', padding: '4rem', borderStyle: 'dashed' }}>
        <Layers size={48} color="var(--muted)" style={{ margin: '0 auto 1.5rem', opacity: 0.5 }} />
        <h3 style={{ color: 'var(--muted)' }}>No flashcards yet</h3>
        <p style={{ color: 'var(--muted)', fontSize: '0.9rem', marginBottom: '2rem' }}>
          Generate cards to practice active recall on your material.
        </p>
        <button className="btn btn-primary" onClick={handleGenerate}>
          <Sparkles size={18} />
          <span>Generate {settings.numCards} Flashcards</span>
        </button>
      </div>
    );
  }

  if (loading) {
    return (
      <div style={{ display: 'flex', justifyContent: 'center', padding: '4rem' }}>
        <Loader2 size={48} className="animate-spin" color="var(--accent)" />
      </div>
    );
  }

  const currentCard = cards[currentIndex];

  return (
    <div className="animate-fade-in">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.5rem' }}>
        <div style={{ display: 'flex', gap: '0.5rem' }}>
          <button className="btn" onClick={handleShuffle} title="Shuffle">
            <Shuffle size={18} />
          </button>
          <button className="btn" onClick={() => { setCurrentIndex(0); setShowAnswer(false); }} title="Restart">
            <RotateCcw size={18} />
          </button>
        </div>
        
        <div style={{ fontSize: '0.9rem', color: 'var(--muted)', fontWeight: 600 }}>
          {currentIndex + 1} / {cards.length}
        </div>

        <button className="btn" onClick={handleExport}>
          <Download size={18} />
          <span>Export CSV</span>
        </button>
      </div>

      <div style={{ position: 'relative', height: '300px', perspective: '1000px', marginBottom: '2rem' }}>
        <div 
          className={`flashcard ${showAnswer ? 'flipped' : ''}`}
          onClick={() => setShowAnswer(!showAnswer)}
        >
          {/* Front */}
          <div className="flashcard-face flashcard-front">
            <div className="fc-accent-bar" />
            <div className="fc-topic">{currentCard.topic}</div>
            <div className="fc-label">Question</div>
            <div className="fc-content">{currentCard.question}</div>
            <div className="fc-hint">Click to reveal answer</div>
          </div>

          {/* Back */}
          <div className="flashcard-face flashcard-back">
            <div className="fc-accent-bar" style={{ background: 'var(--accent2)' }} />
            <div className="fc-topic">{currentCard.topic}</div>
            <div className="fc-label" style={{ color: 'var(--accent2)' }}>Answer</div>
            <div className="fc-content">{currentCard.answer}</div>
            <div className="fc-hint">Click to see question</div>
          </div>
        </div>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
        <button 
          className="btn" 
          onClick={handlePrev} 
          disabled={currentIndex === 0}
          style={{ padding: '1rem' }}
        >
          <ChevronLeft size={20} />
          <span>Previous</span>
        </button>
        <button 
          className="btn" 
          onClick={handleNext} 
          disabled={currentIndex === cards.length - 1}
          style={{ padding: '1rem' }}
        >
          <span>Next</span>
          <ChevronRight size={20} />
        </button>
      </div>

      <style>{`
        .flashcard {
          width: 100%;
          height: 100%;
          position: relative;
          transition: transform 0.6s cubic-bezier(0.4, 0, 0.2, 1);
          transform-style: preserve-3d;
          cursor: pointer;
        }
        .flashcard.flipped {
          transform: rotateY(180deg);
        }
        .flashcard-face {
          position: absolute;
          width: 100%;
          height: 100%;
          backface-visibility: hidden;
          border-radius: 16px;
          border: 1px solid var(--border);
          padding: 2.5rem;
          display: flex;
          flex-direction: column;
          justify-content: center;
          background: var(--surface2);
          overflow: hidden;
        }
        .flashcard-back {
          background: #141f15;
          transform: rotateY(180deg);
          border-color: rgba(71, 255, 196, 0.2);
        }
        .fc-accent-bar {
          position: absolute;
          top: 0; left: 0; right: 0;
          height: 4px;
          background: var(--accent);
        }
        .fc-topic {
          position: absolute;
          top: 1.25rem; right: 1.5rem;
          font-size: 0.75rem;
          font-weight: 600;
          color: var(--muted);
          background: var(--surface);
          padding: 0.25rem 0.75rem;
          border-radius: 100px;
          border: 1px solid var(--border);
        }
        .fc-label {
          font-size: 0.7rem;
          font-weight: 700;
          text-transform: uppercase;
          letter-spacing: 0.1em;
          color: var(--muted);
          margin-bottom: 1rem;
        }
        .fc-content {
          font-size: 1.25rem;
          font-weight: 600;
          line-height: 1.5;
        }
        .fc-hint {
          position: absolute;
          bottom: 1.5rem;
          left: 50%;
          transform: translateX(-50%);
          font-size: 0.75rem;
          color: var(--muted);
          opacity: 0.7;
        }
      `}</style>
    </div>
  );
};

export default Flashcards;
