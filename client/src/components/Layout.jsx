import { Link, NavLink, Outlet, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext.jsx';
import { useTheme } from '../context/ThemeContext.jsx';

export default function Layout() {
  const { user, logout } = useAuth();
  const { theme, toggle } = useTheme();
  const nav = useNavigate();

  const navClass = ({ isActive }) =>
    `px-3 py-2 rounded-lg text-sm font-medium ${
      isActive
        ? 'bg-brand-500 text-white'
        : 'text-slate-600 hover:bg-slate-100 dark:text-slate-300 dark:hover:bg-slate-800'
    }`;

  return (
    <div className="min-h-screen flex flex-col">
      <header className="border-b border-slate-200 dark:border-slate-800 bg-white/80 dark:bg-slate-900/80 backdrop-blur sticky top-0 z-10 print:hidden">
        <div className="max-w-6xl mx-auto px-4 py-3 flex items-center justify-between gap-3">
          <Link to="/dashboard" className="flex items-center gap-2 font-bold text-lg">
            <span className="inline-flex w-8 h-8 rounded-lg bg-brand-500 text-white items-center justify-center">
              📘
            </span>
            <span className="hidden sm:inline">AI Study Generator</span>
          </Link>
          <nav className="flex items-center gap-1">
            <NavLink to="/dashboard" className={navClass}>Dashboard</NavLink>
            <NavLink to="/upload" className={navClass}>Upload</NavLink>
            <NavLink to="/study-planner" className={navClass}>Planner</NavLink>
            <NavLink to="/stats" className={navClass}>Stats</NavLink>
          </nav>
          <div className="flex items-center gap-2">
            <button onClick={toggle} className="btn-ghost" title="Toggle theme">
              {theme === 'dark' ? '☀️' : '🌙'}
            </button>
            <div className="hidden sm:flex flex-col text-right text-xs">
              <span className="font-semibold">{user?.name}</span>
              <span className="text-slate-500">{user?.email}</span>
            </div>
            <button
              onClick={() => {
                logout();
                nav('/login');
              }}
              className="btn-secondary text-sm"
            >
              Logout
            </button>
          </div>
        </div>
      </header>
      <main className="flex-1 max-w-6xl w-full mx-auto px-4 py-6 min-w-0 overflow-x-hidden">
        <Outlet />
      </main>
      <footer className="text-center text-xs text-slate-500 py-4 print:hidden">
        AI Study Material Generator · MCA Final Year Project
      </footer>
    </div>
  );
}
