import React, { useEffect, useState } from 'react';
import { Upload, FileText, Trash2, GitBranch, Zap, ClipboardType } from 'lucide-react';
import { apiGet, apiPost, apiUpload, apiDelete } from '../api';
import { extractPdfPagesInBrowser } from '../utils/pdfExtract';

const VERCEL_SAFE_UPLOAD_BYTES = 4.2 * 1024 * 1024;

export default function Materials({ onStartQuiz }) {
  const [materials, setMaterials] = useState([]);
  const [bySubject, setBySubject] = useState({});
  const [inputMode, setInputMode] = useState('paste'); // 'paste' | 'file'
  const [file, setFile] = useState(null);
  const [pastedText, setPastedText] = useState('');
  const [subject, setSubject] = useState('');
  const [category, setCategory] = useState('Study Notes');
  const [title, setTitle] = useState('');
  const [uploading, setUploading] = useState(false);
  const [message, setMessage] = useState('');

  const loadData = async () => {
    const [matRes, topicRes] = await Promise.all([apiGet('/materials'), apiGet('/topics')]);
    setMaterials(matRes.materials || []);
    setBySubject(topicRes.by_subject || {});
  };

  useEffect(() => {
    loadData();
  }, []);

  const handleFileUpload = async (e) => {
    e.preventDefault();
    if (!file) return;
    const isPdf = file.name.toLowerCase().endsWith('.pdf') || file.type === 'application/pdf';
    if (file.size > VERCEL_SAFE_UPLOAD_BYTES && !isPdf) {
      setMessage('Text file exceeds the 4.2 MB upload limit. Please paste the text directly.');
      return;
    }

    try {
      setUploading(true);
      setMessage('');
      const chosenSubject = subject.trim() || 'General';
      const chosenTitle = title.trim() || file.name.replace(/\.[^/.]+$/, '');
      let res;

      if (isPdf && file.size > VERCEL_SAFE_UPLOAD_BYTES) {
        setMessage('Large PDF detected — extracting text in your browser before indexing...');
        const { pages, totalChars, truncated } = await extractPdfPagesInBrowser(file);
        if (!pages.length || totalChars < 40) {
          setMessage('No readable text found in this PDF (it may be scanned/image-only). Please paste the text or use a text-based PDF.');
          return;
        }
        res = await apiPost('/materials/text', {
          pages,
          title: chosenTitle,
          subject: chosenSubject,
          category,
          filename: file.name,
          file_type: 'PDF',
        });
        const suffix = truncated ? ' (indexed first 580k characters)' : '';
        setMessage(`Indexed "${res.material.title}" (${res.chunks_indexed} searchable RAG chunks)${suffix}.`);
      } else {
        const formData = new FormData();
        formData.append('file', file);
        formData.append('subject', chosenSubject);
        formData.append('category', category);
        formData.append('title', chosenTitle);
        res = await apiUpload('/materials', formData);
        setMessage(`Indexed "${res.material.title}" (${res.chunks_indexed} searchable RAG chunks).`);
      }

      setFile(null);
      setTitle('');
      setSubject('');
      await loadData();
    } catch (err) {
      let detail = '';
      try {
        const parsed = JSON.parse(err?.message || '');
        detail = parsed?.error || '';
      } catch {
        detail = err?.message && err.message.length < 220 ? err.message : '';
      }
      setMessage(detail ? `Upload failed: ${detail}` : 'Upload failed. Please ensure the file is a valid PDF or TXT.');
    } finally {
      setUploading(false);
    }
  };

  const handleTextUpload = async (e, launchQuiz = false) => {
    e.preventDefault();
    if (pastedText.trim().length < 40) {
      setMessage('Please paste at least 40 characters of notes or syllabus content.');
      return;
    }
    try {
      setUploading(true);
      setMessage('');
      const chosenSubject = subject.trim() || 'General';
      const docTitle = title.trim() || `${chosenSubject} Study Notes`;
      const res = await apiPost('/materials/text', {
        title: docTitle,
        subject: chosenSubject,
        category,
        content: pastedText,
      });
      setMessage(`Indexed "${res.material.title}" (${res.chunks_indexed} RAG chunks) → Mapped topic "${res.topic}".`);
      setPastedText('');
      setTitle('');
      setSubject('');
      await loadData();
      if (launchQuiz && onStartQuiz) {
        onStartQuiz({ topic: res.topic || docTitle, subject: chosenSubject });
      }
    } catch (err) {
      setMessage('Could not process text. Please check your input.');
    } finally {
      setUploading(false);
    }
  };

  const handleDelete = async (id) => {
    await apiDelete(`/materials/${id}`);
    await loadData();
  };

  return (
    <div className="grid-2" style={{ alignItems: 'start' }}>
      <div className="left-stack">
        <div className="card">
          <div className="card-header">
            <div className="card-title-row">
              {inputMode === 'paste' ? <ClipboardType size={18} color="var(--green-dark)" /> : <Upload size={18} color="var(--green-dark)" />}
              <h3 className="card-title">Add Study Material</h3>
            </div>
            <div style={{ display: 'flex', gap: 6 }}>
              <button
                type="button"
                className={inputMode === 'paste' ? 'btn-primary' : 'btn-secondary'}
                style={{ padding: '6px 11px', fontSize: 12 }}
                onClick={() => setInputMode('paste')}
              >
                Paste Notes
              </button>
              <button
                type="button"
                className={inputMode === 'file' ? 'btn-primary' : 'btn-secondary'}
                style={{ padding: '6px 11px', fontSize: 12 }}
                onClick={() => setInputMode('file')}
              >
                Upload PDF/TXT
              </button>
            </div>
          </div>

          <form onSubmit={inputMode === 'paste' ? (e) => handleTextUpload(e, false) : handleFileUpload}>
            <div className="form-group">
              <label className="form-label">Document / Topic Title</label>
              <input
                className="input-field"
                placeholder="e.g. Thermodynamics & Heat Transfer / Corporate Law Notes"
                value={title}
                onChange={(e) => setTitle(e.target.value)}
              />
            </div>

            <div className="grid-2">
              <div className="form-group">
                <label className="form-label">Course / Subject Name</label>
                <input
                  className="input-field"
                  placeholder="e.g. Physics, Economics, Biochemistry"
                  value={subject}
                  onChange={(e) => setSubject(e.target.value)}
                />
              </div>
              <div className="form-group">
                <label className="form-label">Category</label>
                <select
                  className="input-field"
                  value={category}
                  onChange={(e) => setCategory(e.target.value)}
                >
                  <option>Study Notes</option>
                  <option>Syllabus</option>
                  <option>Textbook Chapter</option>
                  <option>Previous Exam Paper</option>
                </select>
              </div>
            </div>

            {inputMode === 'paste' ? (
              <div className="form-group">
                <label className="form-label">Paste Syllabus / Notes / Textbook Excerpt</label>
                <textarea
                  className="input-field"
                  rows={5}
                  placeholder="Paste your study notes here (min 40 chars). GapFinder AI will chunk, embed, map topics, and generate a diagnostic quiz from this exact text..."
                  value={pastedText}
                  onChange={(e) => setPastedText(e.target.value)}
                />
              </div>
            ) : (
              <div className="form-group">
                <label className="form-label">Select File (.pdf or .txt)</label>
                <input
                  type="file"
                  accept=".pdf,.txt"
                  className="input-field"
                  onChange={(e) => setFile(e.target.files?.[0] || null)}
                />
              </div>
            )}

            <div style={{ display: 'flex', flexWrap: 'wrap', gap: 10 }}>
              <button
                className="btn-primary"
                type="submit"
                disabled={uploading || (inputMode === 'file' && !file)}
              >
                <Upload size={15} />
                <span>{uploading ? 'Indexing...' : 'Index Material'}</span>
              </button>
              {inputMode === 'paste' && (
                <button
                  type="button"
                  className="btn-secondary"
                  disabled={uploading || pastedText.trim().length < 40}
                  onClick={(e) => handleTextUpload(e, true)}
                >
                  <Zap size={14} /> Index &amp; Start Quiz
                </button>
              )}
            </div>
          </form>

          {message && (
            <p style={{ marginTop: 12, fontSize: 13, color: 'var(--green-dark)', fontWeight: 600 }}>
              {message}
            </p>
          )}
        </div>

        <div className="card">
          <div className="card-header">
            <h3 className="card-title">Uploaded Library ({materials.length})</h3>
          </div>
          <div className="subject-list">
            {materials.map((doc) => (
              <div
                key={doc.id}
                className="subject-item"
                style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}
              >
                <div style={{ display: 'flex', gap: 12, alignItems: 'center' }}>
                  <div className="stat-icon-circle sage">
                    <FileText size={16} />
                  </div>
                  <div>
                    <div style={{ fontWeight: 700, fontSize: 14 }}>{doc.title}</div>
                    <div style={{ fontSize: 12, color: 'var(--text-secondary)' }}>
                      {doc.subject} • {doc.category} • {doc.page_count} pages • {doc.chunk_count} RAG chunks
                    </div>
                  </div>
                </div>
                <button
                  className="icon-btn"
                  onClick={() => handleDelete(doc.id)}
                  title="Remove material"
                >
                  <Trash2 size={15} color="var(--weak-text)" />
                </button>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Intelligent Topic Map */}
      <div className="card">
        <div className="card-header">
          <div className="card-title-row">
            <GitBranch size={18} color="var(--green-dark)" />
            <h3 className="card-title">Intelligent Topic Map</h3>
          </div>
          <span className="avg-pill">Syllabus Hierarchy</span>
        </div>

        {Object.entries(bySubject).map(([subj, topics]) => (
          <div key={subj} style={{ marginBottom: 20 }}>
            <h4
              style={{
                fontSize: 14,
                fontWeight: 700,
                color: 'var(--green-dark)',
                marginBottom: 10,
                textTransform: 'uppercase',
                letterSpacing: '0.04em',
              }}
            >
              {subj}
            </h4>
            <div className="subject-list">
              {topics.map((t) => (
                <div className="subject-item" key={t.id}>
                  <div className="subject-top">
                    <span style={{ fontWeight: 700, fontSize: 14 }}>{t.name}</span>
                    <span className={`badge ${t.status.toLowerCase()}`}>
                      {t.status} ({t.accuracy}%)
                    </span>
                  </div>
                  <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6, marginBottom: 10 }}>
                    {(t.subtopics || []).map((sub, i) => (
                      <span key={i} className="avg-pill" style={{ fontSize: 11.5 }}>
                        {sub}
                      </span>
                    ))}
                  </div>
                  <button
                    className="btn-secondary"
                    onClick={() => onStartQuiz({ topic: t.name, subject: t.subject })}
                  >
                    <Zap size={13} /> Quiz This Topic
                  </button>
                </div>
              ))}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
