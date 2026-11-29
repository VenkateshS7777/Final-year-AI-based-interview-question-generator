export default function Loader({ label = 'Thinking…' }) {
  return (
    <div className="flex items-center gap-2 text-slate-500 text-sm">
      <span className="typing">
        <span></span>
        <span></span>
        <span></span>
      </span>
      <span>{label}</span>
    </div>
  );
}
