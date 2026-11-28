export default function Change({ change }) {
  if (change.added) return <p className="change"><ins>{change.added}</ins></p>
  return (
    <p className="change">
      {change.label && `${change.label} `}<del>{change.before}</del> → <ins>{change.after}</ins>
      {change.unit && <span className="meta"> {change.unit}</span>}
    </p>
  )
}
