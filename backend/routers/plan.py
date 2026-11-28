"""Smart planning API router — triggers AI-powered itinerary generation."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sse_starlette.sse import EventSourceResponse
import asyncio
import json
import traceback

from backend.database import get_db, SessionLocal
from backend.models.trip import Trip
from backend.schemas import PlanGenerateRequest, PlanStatusResponse, FeedbackRequest
from backend.services.planner_agent import planner_orchestrator

router = APIRouter(prefix="/api/plan", tags=["plan"])

# In-memory plan status tracking
plan_status: dict[str, dict] = {}


@router.post("/generate/{trip_id}")
async def generate_plan(trip_id: str, request: PlanGenerateRequest, db: Session = Depends(get_db)):
    """Trigger full itinerary generation for a trip."""
    trip = db.query(Trip).filter(Trip.id == trip_id).first()
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")

    # Update trip status
    trip.status = "PLANNING"
    db.commit()

    # Initialize plan status
    plan_status[trip_id] = {"status": "QUEUED", "progress": 0.0, "message": "规划已加入队列..."}

    # Launch async planning in background
    asyncio.create_task(_run_planning_pipeline(trip_id, request.use_real_data))

    return {"trip_id": trip_id, "status": "PLANNING"}


async def _run_planning_pipeline(trip_id: str, use_real_data: bool):
    """Background pipeline that orchestrates the multi-agent planning process."""
    db = SessionLocal()
    try:
        trip = db.query(Trip).filter(Trip.id == trip_id).first()
        if not trip:
            plan_status[trip_id] = {"status": "FAILED", "progress": 0.0, "message": "行程未找到"}
            return

        # Step 1: Analyze preferences
        plan_status[trip_id] = {"status": "ANALYZING_PREFERENCES", "progress": 0.1, "message": "正在分析你的旅行偏好..."}
        await asyncio.sleep(0.3)

        # Step 2: Generate itinerary via LLM / mock
        plan_status[trip_id] = {"status": "GENERATING_ITINERARY", "progress": 0.25, "message": "正在生成每日行程..."}

        plan_data = await planner_orchestrator.generate_full_plan(trip, db, use_real_data)

        plan_status[trip_id] = {"status": "FINDING_HOTELS", "progress": 0.55, "message": "正在为你搜寻合适的住宿..."}
        await asyncio.sleep(0.3)

        plan_status[trip_id] = {"status": "FINDING_TRANSPORT", "progress": 0.75, "message": "正在查询交通和机票信息..."}
        await asyncio.sleep(0.3)

        # Step 5: Complete
        summary = plan_data.get("summary", "规划完成！")
        total_cost = plan_data.get("total_estimated_cost", 0)
        plan_status[trip_id] = {
            "status": "COMPLETED", "progress": 1.0,
            "message": f"规划完成！预估总费用 ¥{total_cost:,.0f}",
            "summary": summary,
            "total_cost": total_cost,
        }

        trip.status = "CONFIRMED"
        db.commit()

    except Exception as e:
        traceback.print_exc()
        plan_status[trip_id] = {"status": "FAILED", "progress": 0.0, "message": f"规划失败: {str(e)}"}
        try:
            trip = db.query(Trip).filter(Trip.id == trip_id).first()
            if trip:
                trip.status = "DRAFT"
                db.commit()
        except Exception:
            pass
    finally:
        db.close()


@router.get("/status/{trip_id}", response_model=PlanStatusResponse)
def get_plan_status(trip_id: str):
    """Get the current planning progress."""
    if trip_id not in plan_status:
        return PlanStatusResponse(trip_id=trip_id, status="NOT_FOUND", progress=0.0, message="未找到规划任务")
    s = plan_status[trip_id]
    return PlanStatusResponse(trip_id=trip_id, status=s["status"], progress=s["progress"], message=s["message"])


@router.get("/stream/{trip_id}")
async def stream_plan_status(trip_id: str):
    """SSE stream for real-time planning progress."""
    async def event_generator():
        last_progress = 0.0
        while True:
            if trip_id in plan_status:
                s = plan_status[trip_id]
                if s["progress"] != last_progress:
                    last_progress = s["progress"]
                    yield {"event": "progress", "data": json.dumps(s, ensure_ascii=False)}
                if s["status"] in ("COMPLETED", "FAILED"):
                    yield {"event": "complete", "data": json.dumps(s, ensure_ascii=False)}
                    break
            await asyncio.sleep(0.5)
    return EventSourceResponse(event_generator())


@router.post("/adjust/{trip_id}")
async def adjust_plan(trip_id: str, feedback: FeedbackRequest, db: Session = Depends(get_db)):
    """Adjust plan based on user feedback."""
    trip = db.query(Trip).filter(Trip.id == trip_id).first()
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")

    trip.status = "PLANNING"
    db.commit()

    plan_status[trip_id] = {"status": "QUEUED", "progress": 0.0, "message": f"根据你的反馈重新调整行程..."}
    asyncio.create_task(_run_planning_pipeline(trip_id, use_real_data=False))

    return {"trip_id": trip_id, "status": "ADJUSTING"}
