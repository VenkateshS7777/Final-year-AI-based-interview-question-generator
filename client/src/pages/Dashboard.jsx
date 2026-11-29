import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import api from '../lib/api';
import Loader from '../components/Loader.jsx';

export default function Dashboard() {
  const [docs, setDocs] = useState([]);
  const [loading, setLoading] = useState(true);

  const load = async () => {
    setLoading(true);
    try {
      const { data } = await api.get('/documents');
      setDocs(data.documents);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const remove = async (id) => {
    if (!confirm('Delete this document?')) return;
    await api.delete(`/documents/${id}`);
    setDocs((d) => d.filter((x) => x._id !== id));
  };

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold">Your Documents</h1>
          <p className="text-sm text-slate-500">Upload a PDF to start generating study material.</p>
        </div>
        <Link to="/upload" className="btn-primary">
          + New Upload
        </Link>
      </div>

      {loading ? (
        <Loader label="Loading documents…" />
      ) : docs.length === 0 ? (
        <div className="card p-10 text-center">
          <div className="text-5xl mb-3">📄</div>
          <h2 className="font-semibold">No documents yet</h2>
          <p className="text-sm text-slate-500 mb-4">Upload your first PDF to begin.</p>
          <Link to="/upload" className="btn-primary inline-flex">
            Upload PDF
          </Link>
        </div>
      ) : (
        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {docs.map((d) => (
            <div key={d._id} className="card p-5 flex flex-col">
              <div className="flex items-start justify-between">
                <div>
                  <h3 className="font-semibold line-clamp-2">{d.title}</h3>
                  <p className="text-xs text-slate-500 mt-1">
                    {d.pages} pages · {new Date(d.createdAt).toLocaleDateString()}
                  </p>
                </div>
                <button
                  onClick={() => remove(d._id)}
                  className="text-slate-400 hover:text-red-500 text-sm"
                  title="Delete"
                >
                  ✕
                </button>
              </div>
              <div className="mt-4 flex gap-2">
                <Link to={`/documents/${d._id}`} className="btn-primary flex-1 text-sm">
                  Open
                </Link>
                <Link to={`/documents/${d._id}/quiz`} className="btn-secondary text-sm">
                  Quiz
                </Link>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
