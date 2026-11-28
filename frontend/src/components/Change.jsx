// Struck-through and highlighted text is invisible to screen readers, so the meaning is also given in words.
export default function Change({ change }) {
  if (change.added) {
    return <p className="change"><span className="sr-only">Добавя се: </span><ins>{change.added}</ins></p>
  }
  return (
    <p className="change">
      {change.label && `${change.label} `}
      <span className="sr-only">досегашен текст </span><del>{change.before}</del>
      <span aria-hidden="true"> → </span><span className="sr-only">, нов текст </span><ins>{change.after}</ins>
      {change.unit && <span className="meta"> {change.unit}</span>}
    </p>
  )
}
