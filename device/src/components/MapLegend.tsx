import { buildingColours } from '@/building_colours'
import { Drawer as DrawerPrimitive } from '@base-ui/react/drawer'
import {
  Drawer,
  DrawerContent,
  DrawerTrigger,
  DrawerTitle,
} from '@/components/ui/drawer'

export default function MapLegend() {
  return (
    <Drawer swipeDirection="up">
      <DrawerPrimitive.SwipeArea
        swipeDirection="down"
        className="fixed top-0 left-1/2 z-50 -translate-x-1/2 touch-none"
      >
        <DrawerTrigger className="rounded-b-xl bg-white px-4 py-2 text-xs shadow-md">
          Map Info
        </DrawerTrigger>
      </DrawerPrimitive.SwipeArea>

      <DrawerContent className="mx-auto w-[90%] max-w-xs rounded-b-2xl border-0 bg-white p-5 shadow-xl">
        <DrawerTitle className="mb-4 text-center text-base font-medium">
          Map Info
        </DrawerTitle>

        <div className="grid gap-3">
          {/* This is a separate set of items used for stuf like starting location*/}
          <div className="flex items-center gap-4">
            <div className="grid h-8 w-16 shrink-0 place-items-center" aria-hidden="true">
              <span
                className="size-4 rounded-full border-2 border-white shadow-sm"
                style={{ backgroundColor: '#dc2626' }}
              />
            </div>
            <span className="text-sm">Start location</span>
          </div>

          {Object.entries(buildingColours).map(([type, colour]) => (
            <div key={type} className="flex items-center gap-4">
              <div
                className="h-8 w-16 rounded-lg shadow-sm"
                style={{ backgroundColor: colour }}
              />
              <span className="text-sm capitalize">{type}</span>
            </div>
          ))}
        </div>
      </DrawerContent>
    </Drawer>
  )
}