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
          Colours
        </DrawerTrigger>
      </DrawerPrimitive.SwipeArea>

      <DrawerContent className="mx-auto w-[90%] max-w-xs rounded-b-2xl border-0 bg-white p-5 shadow-xl">
        <DrawerTitle className="mb-4 text-center text-base font-medium">
          Colours
        </DrawerTitle>

        <div className="grid gap-3">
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