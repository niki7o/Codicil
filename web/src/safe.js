// Links built from data may only point to the National Assembly or the State Gazette, or to a page of this site.
// Anything else (another host, javascript:, data:) is not rendered as a link.
const OFFICIAL = /^https:\/\/((www|dv)\.)?parliament\.bg(\/|$)/

export function safe(url) {
  if (typeof url !== 'string') return undefined
  if (OFFICIAL.test(url)) return url
  if (url.startsWith('/') && !url.startsWith('//')) return url
  return undefined
}
