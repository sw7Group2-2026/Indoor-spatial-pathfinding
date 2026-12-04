import { MapContainer, TileLayer, Polygon, Polyline, CircleMarker } from 'react-leaflet'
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
      // If it's an exit area, don't display the polygon
      if (shape.space_type === 'exit_area') {
        return false
      }

      // Returns true means it just shows building on every floor
      if (shape.space_type === 'building') {
        return true
      }

      // This checks if the space has got the floor restrictions, if it does we know its
      // a transition area. The floor restriction could for example allow a transition area on both floor 2 and 1
      // or just on floor 1. if the shape's allowed floor is the floor we are currently on in the application,
      // we render it.
      const allowedFloors = shape.transition_area_floor_restriction
      if (allowedFloors !== null) {
        return allowedFloors.includes(selectedFloor)
      }

      // This is the simple thing that filter a shape based on which floor is selected
      return shape.floor === selectedFloor
    })
    .filter((shape) => Array.isArray(shape.polygon) && shape.polygon.length >= 3)
    .map((shape) => ({
      ...shape,
      polygon: shape.polygon.map(([x, y]): Coordinate => {
        const [lng, lat] = proj4('EPSG:25832', 'WGS84', [x, y])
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
        {transformedShapes.map((shape, index) => (
          <Polygon
            key={index}
            positions={shape.polygon}
            smoothFactor={0}
            noClip={true}
            pathOptions={{
              color: 'blue',
              fillColor: buildingColours[shape.space_type ?? ''] ?? '#e5e7eb',
              weight: 0.5,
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
