import L from 'leaflet'

export const markerColours = {
  start: '#dc2626',
  destination: '#15803d',
}

export function createStartIcon(colour = markerColours.start) {
  // Leave room inside the SVG for the white outline.
  const svg = `
    <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 18 18">
      <circle cx="9" cy="9" r="7" fill="${colour}" stroke="white" stroke-width="2" />
    </svg>
  `

  return L.icon({
    iconUrl: `data:image/svg+xml,${encodeURIComponent(svg)}`,
    iconSize: [18, 18],
    iconAnchor: [9, 9],
  })
}

export function createDestinationIcon(colour = markerColours.destination) {
  const svg = `
    <svg xmlns="http://www.w3.org/2000/svg" width="22" height="30" viewBox="0 0 22 30">
      <path
        d="M11 28C9 25 2 17 2 11a9 9 0 0 1 18 0c0 6-7 14-9 17Z"
        fill="${colour}"
        stroke="white"
        stroke-width="1.5"
        stroke-linejoin="round"
      />
      <circle cx="11" cy="11" r="2.75" fill="white" />
    </svg>
  `

  return L.icon({
    iconUrl: `data:image/svg+xml,${encodeURIComponent(svg)}`,
    iconSize: [22, 30],
    iconAnchor: [11, 28],
  })
}