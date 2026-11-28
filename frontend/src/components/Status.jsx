export default function Status({ loading, error, onRetry }) {
  if (loading) return <p className="empty" role="status">Зареждаме данните…</p>
  if (!error) return null
  const message = error.status === 429
    ? 'Направени са твърде много заявки за кратко време. Изчакай минута и опитай отново.'
    : 'Данните не се заредиха. Опитай отново след малко.'
  return (
    <div className="empty" role="alert">
      <p>{message}</p>
      <button className="btn" type="button" onClick={onRetry}>Опитай отново</button>
    </div>
  )
}
