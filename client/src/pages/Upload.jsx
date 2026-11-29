import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../lib/api';

export default function Upload() {
  const nav = useNavigate();
  const [file, setFile] = useState(null);
  const [title, setTitle] = useState('');
  const [err, setErr] = useState('');
  const [progress, setProgress] = useState(0);
  const [uploading, setUploading] = useState(false);

  const submit = async (e) => {
    e.preventDefault();
    setErr('');
    if (!file) return setErr('Please choose a PDF.');
    const fd = new FormData();
    fd.append('file', file);
    if (title) fd.append('title', title);
    setUploading(true);
    try {
      const { data } = await api.post('/documents/upload', fd, {
        headers: { 'Content-Type': 'multipart/form-data' },
        onUploadProgress: (e) =>
          setProgress(e.total ? Math.round((e.loaded / e.total) * 100) : 0),
      });
      nav(`/documents/${data.document.id}`);
    } catch (e) {
      setErr(e?.response?.data?.message || 'Upload failed');
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="max-w-xl mx-auto">
      <h1 className="text-2xl font-bold mb-1">Upload a PDF</h1>
      <p className="text-sm text-slate-500 mb-6">
        Drop your study material — we'll extract text and prep AI features.
      </p>
      <form onSubmit={submit} className="card p-6 space-y-4">
        <div>
          <label className="label">Title (optional)</label>
          <input
            className="input"
            placeholder="e.g. DBMS Unit 3"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
          />
        </div>
        <div>
          <label className="label">PDF File</label>
          <label className="block cursor-pointer border-2 border-dashed border-slate-300 dark:border-slate-600 rounded-lg p-6 text-center hover:bg-slate-50 dark:hover:bg-slate-800">
            <input
              type="file"
              accept="application/pdf"
              className="hidden"
              onChange={(e) => setFile(e.target.files?.[0] || null)}
            />
            <div className="text-3xl">📄</div>
            <div className="mt-2 text-sm font-medium">
              {file ? file.name : 'Click to select a PDF'}
            </div>
            <div className="text-xs text-slate-500 mt-1">Max 15 MB</div>
          </label>
        </div>
        {uploading && (
          <div>
            <div className="h-2 bg-slate-200 dark:bg-slate-700 rounded">
              <div
                className="h-2 bg-brand-500 rounded transition-all"
                style={{ width: `${progress}%` }}
              />
            </div>
            <div className="text-xs text-slate-500 mt-1">{progress}%</div>
          </div>
        )}
        {err && <div className="text-sm text-red-600">{err}</div>}
        <button disabled={uploading} className="btn-primary w-full">
          {uploading ? 'Uploading…' : 'Upload & Extract'}
        </button>
      </form>
    </div>
  );
}
