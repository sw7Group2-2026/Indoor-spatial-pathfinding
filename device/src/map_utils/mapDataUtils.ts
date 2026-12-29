import type { Point, PointOnRoute, MultiPolygon } from '@/types'
import proj4 from 'proj4'

// Example URL for testing. IP_OF_HOST/?floor=2&x=722826.18&y=6172887.49
// Gets a room on the second floor.
// Gets the starting location from the URL parameters.
// If the parameters are missing or invalid we simply return
// the default starting location provided by App.tsx.
export function getStartLocation(
  defaultStartLocation: PointOnRoute,
  floors: number[]
): PointOnRoute {
  const params = new URLSearchParams(window.location.search)

  const floor = params.get('floor')
  const x = params.get('x')
  const y = params.get('y')

  // Return default start location if there isn't anything in the parameters
  if (!floor?.trim() || !x?.trim() || !y?.trim()) {
    return defaultStartLocation
  }

  // Since URL parameters are strings we convert them to numbers
  const floorNumber = Number(floor)
  const point: Point = [Number(x), Number(y)]

  // Check that the floor exists and that both coordinates are valid numbers
  if (!floors.includes(floorNumber) || !point.every(Number.isFinite)) {
    return defaultStartLocation
  }

  return { floor: floorNumber, point }
}


// Our coordinates are stored using EPSG:25832 in the database.
// Since Leaflet expects latitude and longitude we need to convert
// our coordinates to WGS84 before displaying them on the map.
proj4.defs(
  'EPSG:25832',
  '+proj=utm +zone=32 +ellps=GRS80 +units=m +no_defs +type=crs'
)

// Converts a single point from EPSG:25832 to WGS84.
// proj4 returns longitude first and latitude second.
// Since Leaflet expects latitude first we switch them around.
export function toLeafletPoint(point: Point): Point {
  const [lng, lat] = proj4('EPSG:25832', 'WGS84', point)
  return [lat, lng]
}


// Since a MultiPolygon consists of multiple levels of nesting
// we need to loop through each polygon, ring and point in that order.
// We convert each individual point using toLeafletPoint while
// preserving the original structure of the MultiPolygon.
// This ensures that cutouts within polygons are still displayed correctly.
export function toLeafletPolygon(multipolygon: MultiPolygon): MultiPolygon {
  return multipolygon.map(polygon =>
    polygon.map(ring =>
      ring.map(toLeafletPoint)
    )
  )
}