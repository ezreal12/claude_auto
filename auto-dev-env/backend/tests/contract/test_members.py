"""
Contract tests for Members API
FR-001: 회원 등록, FR-002: 횟수권 발급
"""
import pytest
from httpx import AsyncClient
from app.models import Member, SessionPass, Facility, Staff
from sqlalchemy.ext.asyncio import AsyncSession
import uuid


@pytest.mark.asyncio
async def test_create_member_contract(client: AsyncClient, test_db: AsyncSession):
    """POST /api/v1/members should create a new member"""
    # Setup: Create facility first
    facility_id = uuid.uuid4()
    facility = Facility(
        id=facility_id,
        name="Test Gym",
        phone="010-1234-5678",
    )
    test_db.add(facility)
    await test_db.commit()

    # Create member
    response = await client.post(
        "/api/v1/members",
        json={
            "facility_id": str(facility_id),
            "name": "김철수",
            "phone": "010-5555-6666",
        }
    )

    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "김철수"
    assert data["phone"] == "010-5555-6666"
    assert data["is_active"] is True
    assert "id" in data
    assert "created_at" in data


@pytest.mark.asyncio
async def test_list_members_contract(client: AsyncClient, test_db: AsyncSession):
    """GET /api/v1/members should list all members for a facility"""
    # Setup
    facility_id = uuid.uuid4()
    facility = Facility(id=facility_id, name="Test Gym", phone="010-1234-5678")
    test_db.add(facility)
    await test_db.commit()

    # Create members
    member1 = Member(
        facility_id=facility_id,
        name="김철수",
        phone="010-5555-6666",
    )
    member2 = Member(
        facility_id=facility_id,
        name="이영희",
        phone="010-7777-8888",
    )
    test_db.add(member1)
    test_db.add(member2)
    await test_db.commit()

    # List members
    response = await client.get(
        f"/api/v1/members?facility_id={facility_id}"
    )

    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 2
    member_names = [m["name"] for m in data]
    assert "김철수" in member_names
    assert "이영희" in member_names


@pytest.mark.asyncio
async def test_get_member_contract(client: AsyncClient, test_db: AsyncSession):
    """GET /api/v1/members/{id} should return member details"""
    # Setup
    facility_id = uuid.uuid4()
    facility = Facility(id=facility_id, name="Test Gym", phone="010-1234-5678")
    member = Member(facility_id=facility_id, name="김철수", phone="010-5555-6666")
    test_db.add(facility)
    test_db.add(member)
    await test_db.commit()

    # Get member
    response = await client.get(f"/api/v1/members/{member.id}")

    assert response.status_code == 200
    data = response.json()
    assert data["id"] == str(member.id)
    assert data["name"] == "김철수"
    assert data["phone"] == "010-5555-6666"


@pytest.mark.asyncio
async def test_issue_session_pass_contract(client: AsyncClient, test_db: AsyncSession):
    """POST /api/v1/members/{id}/session-passes should issue a session pass"""
    # Setup
    facility_id = uuid.uuid4()
    facility = Facility(id=facility_id, name="Test Gym", phone="010-1234-5678")
    member = Member(facility_id=facility_id, name="김철수", phone="010-5555-6666")
    test_db.add(facility)
    test_db.add(member)
    await test_db.commit()

    # Issue session pass
    response = await client.post(
        f"/api/v1/members/{member.id}/session-passes",
        json={"remaining_sessions": 5}
    )

    assert response.status_code == 201
    data = response.json()
    assert data["remaining_sessions"] == 5
    assert data["member_id"] == str(member.id)
    assert "id" in data
    assert "created_at" in data


@pytest.mark.asyncio
async def test_get_member_session_passes_contract(client: AsyncClient, test_db: AsyncSession):
    """GET /api/v1/members/{id}/session-passes should return all active passes"""
    # Setup
    facility_id = uuid.uuid4()
    facility = Facility(id=facility_id, name="Test Gym", phone="010-1234-5678")
    member = Member(facility_id=facility_id, name="김철수", phone="010-5555-6666")
    pass1 = SessionPass(member_id=member.id, remaining_sessions=5)
    pass2 = SessionPass(member_id=member.id, remaining_sessions=10)
    test_db.add(facility)
    test_db.add(member)
    test_db.add(pass1)
    test_db.add(pass2)
    await test_db.commit()

    # Get passes
    response = await client.get(f"/api/v1/members/{member.id}/session-passes")

    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 2
    total_sessions = sum(p["remaining_sessions"] for p in data)
    assert total_sessions == 15


@pytest.mark.asyncio
async def test_update_member_contract(client: AsyncClient, test_db: AsyncSession):
    """PATCH /api/v1/members/{id} should update member details"""
    # Setup
    facility_id = uuid.uuid4()
    facility = Facility(id=facility_id, name="Test Gym", phone="010-1234-5678")
    member = Member(facility_id=facility_id, name="김철수", phone="010-5555-6666")
    test_db.add(facility)
    test_db.add(member)
    await test_db.commit()

    # Update member
    response = await client.patch(
        f"/api/v1/members/{member.id}",
        json={"name": "김철수 (업데이트)"}
    )

    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "김철수 (업데이트)"
    assert data["phone"] == "010-5555-6666"


@pytest.mark.asyncio
async def test_deactivate_member_contract(client: AsyncClient, test_db: AsyncSession):
    """DELETE /api/v1/members/{id} should deactivate a member"""
    # Setup
    facility_id = uuid.uuid4()
    facility = Facility(id=facility_id, name="Test Gym", phone="010-1234-5678")
    member = Member(facility_id=facility_id, name="김철수", phone="010-5555-6666")
    test_db.add(facility)
    test_db.add(member)
    await test_db.commit()

    member_id = member.id
    assert member.is_active is True

    # Deactivate member
    response = await client.delete(f"/api/v1/members/{member_id}")

    assert response.status_code == 200
    data = response.json()
    assert data["is_active"] is False
