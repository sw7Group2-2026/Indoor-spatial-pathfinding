import proj4 from 'proj4'
import type { PointOnRoute } from '@/types'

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