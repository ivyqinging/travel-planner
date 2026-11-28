from backend.routers.preference import router as preference_router
from backend.routers.trip import router as trip_router
from backend.routers.plan import router as plan_router
from backend.routers.map import router as map_router
from backend.routers.weather import router as weather_router

routers = [preference_router, trip_router, plan_router, map_router, weather_router]
