import { Fragment } from 'react'
import { isOfficial } from '../format.js'

export default function OfficialLinks({ links, separator = ' · ' }) {
  return links.filter(([, url]) => isOfficial(url)).map(([label, url], index) => (
    <Fragment key={url}>
      {index > 0 && separator}
      <a href={url} target="_blank" rel="noopener noreferrer">{label}</a>
    </Fragment>
  ))
}
