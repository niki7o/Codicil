// Every link that leaves Codicil says so, also to screen readers.
export default function ExternalLink({ href, children }) {
  return (
    <a href={href} target="_blank" rel="noopener noreferrer">
      {children}<span className="sr-only"> (отваря се в нов раздел)</span><span aria-hidden="true"> ↗</span>
    </a>
  )
}
