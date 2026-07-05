from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field
from datetime import date
app = FastAPI()

carriers = [
    {"id": 1, "code": "GHN", "name": "Giao Hang Nhanh",
        "max_weight_capacity": 5000, "status": "ACTIVE"},
    {"id": 2, "code": "GHTK", "name": "Giao Hang Tiet Kiem",
        "max_weight_capacity": 3000, "status": "ACTIVE"},
    {"id": 3, "code": "VTP", "name": "Viettel Post",
        "max_weight_capacity": 10000, "status": "SUSPENDED"}
]

shipments = [
    {
        "id": 1,
        "carrier_id": 1,
        "order_reference": "ORD-2026-001",
        "total_weight": 4200,
        "dispatch_date": "2026-07-01",
        "shift": "MORNING"
    }
]


class CreateCarrier(BaseModel):
    id: int
    code: str
    name: str = Field(..., min_length=3)
    max_weight_capacity: int = Field(..., gt=0)
    status: str


class CreateShipment(BaseModel):
    carrier_id: int
    order_reference: str
    total_weight: int = Field(..., gt=0)
    dispatch_date: date
    shift: str


@app.post("/carriers")
def add_carrier(new_carrer: CreateCarrier):
    for carrer in carriers:
        if carrer["id"] == new_carrer.id:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="ID đã tồn tại"
            )
    new_carrer.code = new_carrer.code.upper()
    new_carrer.status = new_carrer.status.upper()
    if new_carrer.status not in ["ACTIVE", "INACTIVE", "SUSPENDED"]:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="status chỉ ở 1 trong 3 trạng thái ACTIVE, INACTIVE, SUSPENDED"
        )
    carriers.append(new_carrer.model_dump())
    return new_carrer


@app.get("/carriers", status_code=status.HTTP_200_OK)
def show_carriers(keyword: str | None = None, statu_car: str | None = None, min_weight: int | None = None):
    list_filter = carriers
    if keyword:
        list_filter = [
            c for c in list_filter if keyword in c["name"] or keyword in c["code"]]
    if statu_car:
        if status not in ["ACTIVE", "INACTIVE", "SUSPENDED"]:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                detail="status chỉ ở 1 trong 3 trạng thái ACTIVE, INACTIVE, SUSPENDED"
            )
        list_filter = [c for c in list_filter if c["status"] == statu_car]
    if min_weight:
        list_filter = [
            c for c in list_filter if c["max_weight_capacity"] >= min_weight]
    return list_filter


@app.get("/carriers/{carrier_id}")
def search_carrer(carrier_id: int):
    search_car = next((c for c in carriers if c["id"] == carrier_id), None)
    if search_car is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Carrier not found"
        )
    return search_car


@app.put("/carriers/{carrier_id}")
def update_carrer(carrier_id, update_car: CreateCarrier):
    search_car = next((c for c in carriers if c["id"] == carrier_id), None)
    if search_car is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Carrier not found"
        )
    search_car["code"] = update_car.code
    search_car["name"] = update_car.name
    search_car["max_weight_capacity"] = update_car.max_weight_capacity
    search_car["status"] = update_car.status
    if update_car.status not in ["ACTIVE", "INACTIVE", "SUSPENDED"]:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="status chỉ ở 1 trong 3 trạng thái ACTIVE, INACTIVE, SUSPENDED"
        )
    return search_car


@app.delete("/carriers/{carrier_id}", status_code=status.HTTP_200_OK)
def delete_carrer(carrier_id):
    search_car = next((c for c in carriers if c["id"] == carrier_id), None)
    if search_car is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Carrier not found"
        )
    carriers.remove(search_car)
    return search_car


@app.post("/shipments")
def add_shipment(new_shipment: CreateShipment):
    is_carrer_id = None
    for carrer in carriers:
        if carrer["id"] == new_shipment.carrier_id:
            is_carrer_id = carrer
            break
    if is_carrer_id is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tồn tại ID của đối tác vận chuyển này"
        )
    if is_carrer_id["status"] != "ACTIVE":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Đối tác này hiện không làm việc"
        )
    if new_shipment.total_weight > is_carrer_id["max_weight_capacity"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Số lượng vượt quá quy định"
        )
    if new_shipment.shift.upper() not in ["MORNING", "AFTERNOON", "NIGHT"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="shift chỉ ở 1 trong 3 trạng thái MORNING, AFTERNOON, NIGHT"
        )
    data = new_shipment.model_dump()
    data["id"] = len(shipments) + 1
    data.shift = data.shift.upper()
    shipments.append(data)

    return new_shipment


@app.get("/shipments", status_code=status.HTTP_200_OK)
def show_ship():
    return shipments
