import React, { useState } from 'react';
import { 
  CheckCircle2, 
  XCircle, 
  ChevronRight, 
  RotateCcw, 
  Sparkles,
  Loader2,
  Target,
  Trophy
} from 'lucide-react';
import { generateQuiz as apiGenerateQuiz } from '../services/api';

const Quiz = ({ documentId, settings }) => {
  const [questions, setQuestions] = useState([]);
  const [currentIndex, setCurrentIndex] = useState(0);
  const [answers, setAnswers] = useState({});
  const [submitted, setSubmitted] = useState({});
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [quizDone, setQuizDone] = useState(false);

  const handleGenerate = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await apiGenerateQuiz({
        document_id: documentId,
        num_questions: settings.numQuestions,
        difficulty: settings.difficulty
      });
      setQuestions(res.data.quiz);
      setCurrentIndex(0);
      setAnswers({});
      setSubmitted({});
      setQuizDone(false);
    } catch (err) {
      setError('Failed to generate quiz');
    } finally {
      setLoading(false);
    }
  };

  const handleOptionSelect = (option) => {
    if (submitted[currentIndex]) return;
    setAnswers({ ...answers, [currentIndex]: option });
  };

  const handleSubmit = () => {
    setSubmitted({ ...submitted, [currentIndex]: true });
  };

  const handleNext = () => {
    if (currentIndex < questions.length - 1) {
      setCurrentIndex(currentIndex + 1);
    } else {
      setQuizDone(true);
    }
  };

  const calculateScore = () => {
    let score = 0;
    questions.forEach((q, idx) => {
      if (answers[idx] === q.correct) score++;
    });
    return score;
  };

  if (!questions.length && !loading) {
    return (
      <div className="card" style={{ textAlign: 'center', padding: '4rem', borderStyle: 'dashed' }}>
        <Target size={48} color="var(--muted)" style={{ margin: '0 auto 1.5rem', opacity: 0.5 }} />
        <h3 style={{ color: 'var(--muted)' }}>No quiz generated yet</h3>
        <p style={{ color: 'var(--muted)', fontSize: '0.9rem', marginBottom: '2rem' }}>
          Test your knowledge with multiple choice questions.
        </p>
        <button className="btn btn-primary" onClick={handleGenerate}>
          <Sparkles size={18} />
          <span>Generate {settings.numQuestions} Question Quiz</span>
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

  if (quizDone) {
    const score = calculateScore();
    const percent = Math.round((score / questions.length) * 100);
    
    return (
      <div className="card animate-fade-in" style={{ textAlign: 'center', padding: '3rem' }}>
        <Trophy size={64} color="var(--accent)" style={{ margin: '0 auto 1.5rem' }} />
        <h2 style={{ fontSize: '2rem', marginBottom: '0.5rem' }}>Quiz Complete!</h2>
        <div style={{ fontSize: '3rem', fontWeight: 700, color: 'var(--accent)', fontFamily: 'var(--font-mono)' }}>
          {score} / {questions.length}
        </div>
        <p style={{ color: 'var(--muted)', marginBottom: '2rem' }}>You scored {percent}%</p>
        
        <button className="btn btn-primary" onClick={handleGenerate}>
          <RotateCcw size={18} />
          <span>Try Another Quiz</span>
        </button>
      </div>
    );
  }

  const currentQ = questions[currentIndex];
  const isSubmitted = submitted[currentIndex];
  const selectedOption = answers[currentIndex];

  return (
    <div className="animate-fade-in">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.5rem' }}>
        <div style={{ fontSize: '0.9rem', color: 'var(--muted)', fontWeight: 600 }}>
          Question {currentIndex + 1} of {questions.length}
        </div>
        <div className="status-pill status-ok" style={{ textTransform: 'uppercase', letterSpacing: '0.05em' }}>
          {settings.difficulty}
        </div>
      </div>

      <div className="card" style={{ background: 'var(--surface2)', padding: '2rem', marginBottom: '1.5rem' }}>
        <h3 style={{ fontSize: '1.25rem', lineHeight: '1.4' }}>{currentQ.question}</h3>
      </div>

      <div style={{ display: 'grid', gap: '0.75rem', marginBottom: '2rem' }}>
        {currentQ.options.map((option, idx) => {
          let optionStyle = {};
          if (isSubmitted) {
            if (option === currentQ.correct) {
              optionStyle = { borderColor: 'var(--green)', background: 'rgba(71, 255, 196, 0.1)', color: 'var(--green)' };
            } else if (option === selectedOption) {
              optionStyle = { borderColor: 'var(--red)', background: 'rgba(255, 77, 109, 0.1)', color: 'var(--red)' };
            }
          } else if (selectedOption === option) {
            optionStyle = { borderColor: 'var(--accent)', background: 'var(--accent-muted)' };
          }

          return (
            <button 
              key={idx}
              className="btn"
              onClick={() => handleOptionSelect(option)}
              disabled={isSubmitted}
              style={{ 
                justifyContent: 'flex-start', 
                padding: '1rem 1.5rem', 
                textAlign: 'left',
                fontSize: '1rem',
                ...optionStyle
              }}
            >
              {option}
            </button>
          );
        })}
      </div>

      {isSubmitted && (
        <div className="animate-fade-in" style={{ marginBottom: '2rem' }}>
          <div className="card" style={{ borderLeft: '4px solid var(--accent)', background: 'var(--surface2)' }}>
            <h4 style={{ fontSize: '0.8rem', textTransform: 'uppercase', color: 'var(--accent)', marginBottom: '0.5rem' }}>Explanation</h4>
            <p style={{ fontSize: '0.95rem', color: 'var(--muted)', lineHeight: '1.6' }}>{currentQ.explanation}</p>
          </div>
        </div>
      )}

      <div style={{ display: 'flex', justifyContent: 'flex-end' }}>
        {!isSubmitted ? (
          <button className="btn btn-primary" onClick={handleSubmit} disabled={!selectedOption}>
            <span>Submit Answer</span>
            <CheckCircle2 size={18} />
          </button>
        ) : (
          <button className="btn btn-primary" onClick={handleNext}>
            <span>{currentIndex === questions.length - 1 ? 'Finish Quiz' : 'Next Question'}</span>
            <ChevronRight size={18} />
          </button>
        )}
      </div>
    </div>
  );
};

export default Quiz;
