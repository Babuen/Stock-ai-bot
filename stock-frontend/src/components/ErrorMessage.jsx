export default function ErrorMessage({ message, onRetry }) {
  return <div className="error-message"><span>!</span><div><strong>Unable to load data</strong><p>{message}</p></div>{onRetry && <button className="button ghost" onClick={onRetry}>Retry</button>}</div>;
}
