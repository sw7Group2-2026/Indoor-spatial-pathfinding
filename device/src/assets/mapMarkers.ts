import L from 'leaflet'

export const markerColours = {
  start: '#dc2626',
  destination: '#15803d',
}

function createPinIcon(colour: string) {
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

export function createStartIcon(colour = markerColours.start) {
  return createPinIcon(colour)
}

export function createDestinationIcon(colour = markerColours.destination) {
  return createPinIcon(colour)
}