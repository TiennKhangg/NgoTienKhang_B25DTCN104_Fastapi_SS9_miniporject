from fastapi import FastAPI,Request,Query,status,HTTPException
from pydantic import BaseModel, Field
from typing import Optional, Any
from datetime import datetime,timezone
class ResponseEnvelope(BaseModel):
    statusCode : int
    message : str
    data : Any = None
    error: Optional[str] = None
    timestamp : str
    path: str

class TaskCreateSchema(BaseModel):
    title: str
    description : str
    assignee : str
    priority : int
class TaskStatusUpdateSchema(BaseModel):
    status: str
tasks_db = [
    {
        "id": 1, 
        "title": "Thiet ke database Shop AI", 
        "description": "Xay dung bang va toi uu index", 
        "assignee": "QuyDev", 
        "priority": 1, 
        "status": "todo",
        "created_at": "2026-07-01T09:00:00Z"
    },
    {
        "id": 2, 
        "title": "Code bo API Authen", 
        "description": "Trien khai filter verify JWT token", 
        "assignee": "FixerQ", 
        "priority": 2, 
        "status": "done",
        "created_at": "2026-07-01T10:00:00Z"
    }
]
def create_response(status_code, message, data, request):
    return{
        "statusCode": status_code,
        "message":message,
        "data" : data,
        "error": None,
        "timestamp" : datetime.now(timezone.utc).isoformat(),
        "path": request.url.path
    }
app = FastAPI()
@app.get("/tasks")
def get_all_tasks(request : Request,
    status: Optional[str] = Query(default = None)):
    result = tasks_db
    if status:
        result = [
            task
            for task in tasks_db
                if task["status"].lower() == status.lower()
        ]
    return result
    
@app.post("/tasks",response_model = ResponseEnvelope,status_code = 201)
def create_task(task_in: TaskCreateSchema, request: Request):
    for task in tasks_db:
        if task["title"] == task_in.title:
            raise HTTPException(
                status_code=400,
                detail = "ERR-TASK-01: Tiêu đề công việc đã tồn tại."
            )
    new_id = max([task["id"] for task in tasks_db],default=0) + 1
    new_task = {
        "id" :new_id,
        "title" : task_in.title,
        "description" : task_in.description,
        "assignee" : task_in.assignee,
        "priority" : task_in.priority,
        "status" : "todo",
        "created_at" : datetime.now(timezone.utc).isoformat()
    }
    tasks_db.append(new_task)
    return create_response(
        201,
        "Tạo công việc thành công",
        new_task,
        request
    )

@app.put("/task/{task_id}",response_model = ResponseEnvelope)
def update_task_status(
    task_id:int,
    status_in : TaskStatusUpdateSchema,
    request: Request
):
    for task in tasks_db:
        if task["id"] == task_id:
            if task["status"] == "done":
                raise HTTPException(
                    status_code=400,
                    detail="ERR-TASK-04: Công việc đã hoàn thành, không thể cập nhật trạng thái."

                )
            task["status"] = status_in.status
            return create_response(
                status_code= 200,
                message="Cập  nhật tiến độ công việc thành công",
                data = task,
                request=request
            )
    raise HTTPException(
        status_code=404,
        detail="ERR-TASK-03 (HTTP 404 Not Found)"
    )

@app.get("/tasks/analytics/dashboard")
def get_dashboard_analytics():
    completed = 0
    total_task = len(tasks_db)
    for i in tasks_db:
        if i["status"] == "done":
            completed += 1
    percentage = 0
    if total_task >0:
        percentage = completed/total_task * 100
    return{
        "statusCode" : 200,
        "message" : "Lấy số liệu thống kê hiệu suất nhóm thành công!",
        "data" :{
            "total_task" :total_task,
            "completed_tasks" : completed,
            "completion_rate_percentage" : percentage
        },
        "error" : None,
        "timestamp" : datetime.now(timezone.utc).isoformat(),
        "path" : "/tasks/analytics/dashboard"

        
    }