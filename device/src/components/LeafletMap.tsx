import { MapContainer, TileLayer, Polygon, Polyline, Pane, Marker } from 'react-leaflet'
import type { LatLngExpression } from 'leaflet'
import L from 'leaflet'
import type { Shape, RouteSegment, PointOnRoute, RouteDestination } from '@/types'
import { getShapeStyle } from '@/map_utils/building_colours'
import { useState } from 'react'
import 'leaflet-rotate'
import { createDestinationIcon, createStartIcon } from '@/map_utils/mapMarkers'
import { toLeafletPoint, toLeafletPolygon } from '@/map_utils/mapDataUtils'

const rotationOptions = {
  rotate: true,
  touchRotate: true,
  touchZoom: true,
  rotateControl: true,
}

// Overriding the normal latLngToLayerPoint function to make
// the polygon rendering more precise at different zoom levels.
// Leaflet does some pixel rounding when displaying coordinates
// Using this ovverride preserves the pixels as fractions instead
// This is more precise and fixes the problem
L.Map.include({
  latLngToLayerPoint(this: L.Map, latlng: LatLngExpression) {
    return this.project(L.latLng(latlng))
      .subtract(this.getPixelOrigin())
  },
})

const startIcon = createStartIcon()
const destinationIcon = createDestinationIcon()

interface LeafletMapProps {
  shapes: Shape[]
  selectedFloor: number
  route: RouteSegment[]
  startLocation: PointOnRoute
  destination: RouteDestination | null
}


export default function LeafletMap({
  shapes,
  selectedFloor,
  route,
  startLocation,
  destination,
}: LeafletMapProps) {

  // Convert start position to denmark
  const startPosition = toLeafletPoint(startLocation.point)

  // Since page rerenders each time a route is gotten, these values update as well
  // Get the last segment of the entire route for desetination
  const destinationSegment = route[route.length - 1]
  const destinationPositions =
    destination && destinationSegment?.floor === selectedFloor
      ? toLeafletPolygon(destination.multi_polygon)
      : null

  // This just gets center of the destination and places pin there instead
  const destinationBounds = destinationPositions ? L.polygon(destinationPositions).getBounds() : null
  const destinationPin = destinationBounds?.isValid() ? destinationBounds.getCenter() : null

  // The coordinates for shapes has already been converted in app.tsx
  // The functions below just filter based on space type for the layering of the map
  const visibleShapes = shapes.filter(shape =>
    shape.space_type !== 'exit_area' &&
    shape.floor_visibility.includes(selectedFloor)
  )

  // This contains the building outline. It's buildings since
  // Future solution could potentially have more, but in our case we just have 1
  const buildings = visibleShapes.filter(shape => shape.space_type === 'building')

  // This consists of all indoor spaces and transition areas
  const spaces = visibleShapes.filter(shape => shape.space_type !== 'building')

  // This gets all segments for a given route on a floor if one exists
  // Then it converts all points for those lines into leaflet points
  // Polyline then constructs a line that represents the route through leaflet
  const routePositions = route
    .filter(segment => segment.floor === selectedFloor)
    .map(segment => segment.points.map(toLeafletPoint))


  // Since i'm doing custom rendering and leaflet doesnt like to render things outside of the viewpane
  // i add something called render padding that pads the render so that users can scroll on the map
  // without issue
  const [renderers] = useState(() => ({
    buildings: L.svg({ pane: 'buildings', padding: 1 }),
    spaces: L.svg({ pane: 'spaces', padding: 1 }),
    routes: L.svg({ pane: 'routes', padding: 1 }),
  }))

  // Leaflet but for react
  // Disabled zoomsnap since it caused buggy rotation
  return (
    <MapContainer
      {...rotationOptions}
      center={startPosition}
      zoom={19}
      minZoom={17}
      maxZoom={22}
      style={{ height: '100%', width: '100%' }}
      bounceAtZoomLimits={false}
      zoomSnap={0}
      wheelPxPerZoomLevel={60}
    >
      {/* Layer 1 - The OpenStreetMap base */}
      <TileLayer
        attribution='&copy; OpenStreetMap contributors'
        url="https://tile.openstreetmap.org/{z}/{x}/{y}.png"
        maxNativeZoom={19}
        maxZoom={22}
      />

      {/* Layer 2 - Building outlines */}
      <Pane name="buildings" pane="overlayPane" style={{ zIndex: 350 }}>
        {buildings.map((shape, index) => (
          <Polygon
            key={index}
            renderer={renderers.buildings}
            positions={shape.multipolygon}
            smoothFactor={0}
            noClip
            pathOptions={getShapeStyle(shape.space_type)}
          />
        ))}
      </Pane>

      {/* Layer 3 - Indoor spaces and transition areas */}
      <Pane name="spaces" pane="overlayPane" style={{ zIndex: 400 }}>
        {spaces.map((shape, index) => (
          <Polygon
            key={`${selectedFloor}-${index}`}
            renderer={renderers.spaces}
            positions={shape.multipolygon}
            smoothFactor={0}
            noClip
            pathOptions={getShapeStyle(shape.space_type)}
          />
        ))}
      </Pane>

      {/* Layer 4: The route layer */}
      <Pane name="routes" pane="overlayPane" style={{ zIndex: 450 }}>
        {destinationPositions && (
          <Polygon
            renderer={renderers.routes}
            positions={destinationPositions}
            pathOptions={{
              color: '#dc2626',
              weight: 2,
              fillColor: '#dc2626',
              fillOpacity: 0.2,
            }}
            interactive={false}
          />
        )}
        {routePositions.length > 0 && (
          <Polyline
            renderer={renderers.routes}
            positions={routePositions}
            pathOptions={{
              color: 'red',
              weight: 3,
              opacity: 1,
            }}
          />
        )}

      </Pane>
      {startLocation.floor === selectedFloor && (
        <Marker
          position={startPosition}
          icon={startIcon}
          alt="Start location"
          interactive={false}
          keyboard={false}
        />
      )}
      {destinationPin && (
        <Marker
          position={destinationPin}
          icon={destinationIcon}
          alt="Destination"
        />
      )}

    </MapContainer>
  )
}