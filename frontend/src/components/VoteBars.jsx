const ROWS = [['for', 'За'], ['against', 'Против'], ['abstained', 'Въздържали се']]

// All bars share one colour: the page reports the vote without judging it. The numbers carry the meaning.
export default function VoteBars({ vote }) {
  return (
    <div className="vote">
      {ROWS.map(([key, label]) => (
        <div key={key} className="vote-row">
          <span>{label}</span>
          <i aria-hidden="true"><b style={{ width: `${(100 * vote[key]) / vote.present}%` }} /></i>
          <strong>{vote[key]}</strong>
        </div>
      ))}
    </div>
  )
}
