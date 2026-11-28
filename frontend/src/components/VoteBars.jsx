const ROWS = [['for', 'За'], ['against', 'Против'], ['abstained', 'Въздържали се']]

// All bars share one colour: the page reports the vote without judging it.
export default function VoteBars({ vote }) {
  return (
    <div className="vote">
      {ROWS.map(([key, label]) => (
        <div key={key} style={{ display: 'contents' }}>
          <span>{label}</span>
          <i><b style={{ width: `${(100 * vote[key]) / vote.present}%` }} /></i>
          <strong>{vote[key]}</strong>
        </div>
      ))}
    </div>
  )
}
