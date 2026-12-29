export const buildingColours: Record<string, string> = {
  corridor: '#fff1bb',
  room: '#cbe2ef',
  common_area: '#e4d6ef',
  stairs: '#8eb9e1',
  elevator: '#ffce88',
  building: '#ffffff',
}

// Returns styling colour for leaflet polygons
export function getShapeStyle(spaceType: string | null) {
  return {
    color: 'black',
    weight: 1,
    fillColor: buildingColours[spaceType ?? ''] ?? '#e5e7eb',
    fillOpacity: 1,
  }
}