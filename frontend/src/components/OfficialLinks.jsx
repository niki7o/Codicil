import { isOfficial } from '../format.js'
import ExternalLink from './ExternalLink.jsx'

export default function OfficialLinks({ links, label = 'Провери в оригинала' }) {
  const shown = links.filter(([, url]) => isOfficial(url))
  if (!shown.length) return null
  return (
    <div className="sources">
      <p className="sources-label">{label}:</p>
      <ul>
        {shown.map(([text, url]) => <li key={url}><ExternalLink href={url}>{text}</ExternalLink></li>)}
      </ul>
    </div>
  )
}
