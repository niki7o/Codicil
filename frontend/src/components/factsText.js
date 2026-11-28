// Only the facts and links shown on the card. It never writes an opinion for the user.
export function factsText(example, standing) {
  const { change } = example
  const changeLine = change.added
    ? change.added
    : `Промяна: ${change.label ? `${change.label} ` : ''}беше ${change.before} → ${change.after}${change.unit ? ` ${change.unit}` : ''}`
  return [
    example.title, ...example.docs, '', changeLine, ...example.quote, '',
    ...example.facts.map(([label, value]) => `${label}: ${value}`),
    ...(example.note ? [example.note] : []), '',
    ...example.links.map(([label, url]) => `${label}: ${url}`), '',
    standing, '', 'Моята позиция:', '',
  ].join('\n')
}
