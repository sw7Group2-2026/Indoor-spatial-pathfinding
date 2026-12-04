import { MapContainer, TileLayer, Polygon, Polyline, CircleMarker, Pane } from 'react-leaflet'
import type { LatLngExpression } from 'leaflet'
import L from 'leaflet'
import type { Shape, Coordinate, RouteSegment, PointOnRoute } from '@/types'
import proj4 from 'proj4'
import { buildingColours } from '@/building_colours'

type LeafletMapProps = {
  shapes: Shape[]
  selectedFloor: number
  route: RouteSegment[]
  startLocation: PointOnRoute
}

export default function LeafletMap({
  shapes,
  selectedFloor,
  route,
  startLocation,
}: LeafletMapProps) {


  proj4.defs(
    'EPSG:25832',
    '+proj=utm +zone=32 +ellps=GRS80 +units=m +no_defs +type=crs'
  )

  // Convert start position to denmark
  const [startLng, startLat] = proj4('EPSG:25832', 'WGS84', startLocation.point)

const transformedShapes = shapes
  .filter((shape) => {
    // Don't show exit area
    if (shape.space_type === 'exit_area') {
      return false
    }

    // Display building regardless of floor
    if (shape.space_type === 'building') {
      return true
    }

    // Check transition area floor restrictions
    const allowedFloors = shape.transition_area_floor_restriction
    if (allowedFloors !== null) {
      return allowedFloors.includes(selectedFloor)
    }

    // Display shapes on the selected floor
    return shape.floor === selectedFloor
  })
  .filter((shape) =>
    Array.isArray(shape.polygon) &&
    (shape.space_type === 'building'
      ? shape.polygon.length > 0
      : shape.polygon.length >= 3)
  )
  .map((shape) => ({
    ...shape,

    // Buildings are MultiPolygons so treat them as
    polygon: shape.space_type === 'building'
      ? (shape.polygon as unknown as Coordinate[][][]).map(
          (polygon) =>
            polygon.map((ring) =>
              ring.map(([x, y]): Coordinate => {
                const [lng, lat] = proj4(
                  'EPSG:25832', 'WGS84', [x, y]
                )
                return [lat, lng]
              })
            )
        )

      // Everything else is a normal polygon
      : shape.polygon.map(([x, y]): Coordinate => {
          const [lng, lat] = proj4(
            'EPSG:25832', 'WGS84', [x, y]
          )
          return [lat, lng]
        }),
  }))
    

  const points: LatLngExpression[][] = route
    .filter((segment) => segment.floor === selectedFloor)
    .map((segment) =>
      segment.points.map(([x, y]): Coordinate => {
        const [lng, lat] = proj4('EPSG:25832', 'WGS84', [x, y])
        return [lat, lng]
      })
    )

  // Overriding normal latlng to make more precise polygon smoothing at any zoom level
  // It was broken with previous zoom lvl
  L.Map.include({
    latLngToLayerPoint(latlng: LatLngExpression) {
      return this.project(L.latLng(latlng))
        .subtract(this.getPixelOrigin())
    },
  })

  // Leaflet but for react
  return (
    <MapContainer
      center={[55.650666, 12.541614]}
      zoom={19}
      minZoom={5}
      maxZoom={22}
      preferCanvas={true}
      style={{ height: '100%', width: '100%' }}
    >
      <TileLayer
        attribution='&copy; OpenStreetMap contributors'
        url="https://tile.openstreetmap.org/{z}/{x}/{y}.png"
        maxNativeZoom={19}
         maxZoom={22}
      />
      <Pane name="buildings" style={{ zIndex: 350 }} />
      <Pane name="spaces" style={{ zIndex: 400 }} />
      <Pane name="routes" style={{ zIndex: 450 }} />
      <Pane name="start-location" style={{ zIndex: 500 }} />

{transformedShapes.map((shape, index) => (
  <Polygon
    key={index}
    pane={shape.space_type === 'building' ? 'buildings' : 'spaces'}
    positions={shape.polygon}
    smoothFactor={0}
    noClip={true}
    pathOptions={{
      color: 'black',
      fillColor: buildingColours[shape.space_type ?? ''] ?? '#e5e7eb',
      weight: 1,
      fillOpacity: shape.space_type === 'building' ? 1 : 0.7,
    }}
  />
))}

      <Polyline
        positions={points}
        pathOptions={{
          color: 'red',
          weight: 1,
          opacity: 0.8,
        }}
      />
      {startLocation.floor === selectedFloor && (
        <CircleMarker
          center={[startLat, startLng]}
          radius={7}
          pathOptions={{
            color: '#ffffff',
            weight: 2,
            fillColor: '#dc2626',
            fillOpacity: 1,
          }}
        />
      )}
    </MapContainer>
  )
}
