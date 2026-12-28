// Use type for unions, tuples, and aliases of existing types.
// Examples:
//   type Floor = 0 | 1 | 2
//   type Point = [number, number]
//   type ShapeId = string

// Use interface by default for object shapes, including React props
// and API response objects. Although if you are using an imported interface as a type, you usually use import type
// Also react props are usually bundled together with the component itself, so if something says "Props" it should usually 
// be in the same file as the component its provided for
// Example:
//   interface LeafletMapProps {
//     shapes: Shape[]
//     selectedFloor: number
//   }

export type Point = [number, number]
export type LinearRing = Point[]
export type Polygon = LinearRing[]
export type MultiPolygon = Polygon[]

export interface Shape {
    floor_visibility: number[]
    space_type: string | null
    multipolygon: MultiPolygon
}

export interface MapResponse {
    shapes: Shape[]
}


export interface RouteSegment {
    floor: number
    points: Point[]
}

export interface RouteDestination {
  room_id: number
  multi_polygon: MultiPolygon
}

export interface RouteResponse {
  route: RouteSegment[]
  destination: RouteDestination | null
}

export interface PointOnRoute {
  floor: number
  point: Point
}