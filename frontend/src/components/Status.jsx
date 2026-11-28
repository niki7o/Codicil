export default function Status({ loading, error, onRetry }) {
  if (loading) return <p className="empty" role="status">Зареждане…</p>
  if (!error) return null
  const message = error.status === 429
    ? 'Твърде много заявки. Изчакай минута и опитай пак.'
    : 'Данните не се заредиха. Провери дали сървърът работи.'
  return (
    <div className="empty" role="alert">
      <p>{message}</p>
      <button className="btn" type="button" onClick={onRetry}>Опитай пак</button>
    </div>
  )
}
