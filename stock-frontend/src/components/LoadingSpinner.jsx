export default function LoadingSpinner({ label = "Loading market data…" }) {
  return <div className="state-message"><span className="spinner" />{label}</div>;
}
