import proj4 from 'proj4'
import { pointOnFeature, pointToPolygonDistance, polygon } from '@turf/turf'
import type { PointOnRoute, Shape } from '@/types'

proj4.defs(
  'EPSG:25832',
  '+proj=utm +zone=32 +ellps=GRS80 +units=m +no_defs +type=crs',
)

export function getGpsStart(floor: number): Promise<PointOnRoute | null> {
  if (!navigator.geolocation) return Promise.resolve(null)

  return new Promise((resolve) => {
    navigator.geolocation.getCurrentPosition(
      ({ coords }) => {
        const [x, y] = proj4('WGS84', 'EPSG:25832', [
          coords.longitude,
          coords.latitude,
        ])

        resolve({ floor, point: [x, y] })
      },
      () => resolve(null),
      { enableHighAccuracy: true, timeout: 8000, maximumAge: 0 },
    )
  })
}

export function findNearbyStart(
  location: PointOnRoute,
  shapes: Shape[],
): PointOnRoute | null {
  const gps = proj4('EPSG:25832', 'WGS84', location.point)
  let closest: ReturnType<typeof polygon> | null = null
  let bestDistance = 10 // Maximum distance in metres for this test.

  for (const shape of shapes) {
    if (shape.space_type === 'building' || shape.polygon.length < 3) continue

    const isOnFloor =
        shape.transition_area_floor_restriction?.includes(location.floor)
        ?? (shape.floor === location.floor)

    if (!isOnFloor) continue

    // Turf expects closed outline
    const outline = shape.polygon.map((point) => proj4('EPSG:25832', 'WGS84', point))
    const area = polygon([[...outline, outline[0]]])

    // Returns negative distance if point is inside area
    const distance = Math.max(0, pointToPolygonDistance(gps, area, { units: 'meters' }))

    if (distance <= bestDistance) {
      closest = area
      bestDistance = distance
    }
  }

  if (!closest) return null

  const [lng, lat] = pointOnFeature(closest).geometry.coordinates
  const [x, y] = proj4('WGS84', 'EPSG:25832', [lng, lat])
  return { floor: location.floor, point: [x, y] }
}